from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
import json, random

app = Flask(__name__)
app.secret_key = 'intelligentgym_secret_2024'

try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
    client.server_info()
    db = client['intelligent_gym']
    print("Connected to MongoDB")
except Exception as e:
    print(f"MongoDB not available, using in-memory storage: {e}")
    db = None

memory_db = {'users': [], 'exercise_logs': [], 'attendance': [], 'bookings': []}

# ─── DATA ───────────────────────────────────────────────────────────────────

EXERCISES = {
    'beginner': {
        'gym': [
            {'name':'Dumbbell Curl','sets':3,'reps':10,'muscle':'Biceps','calories':80,'duration':12,
             'how_to':['Stand with feet shoulder-width apart','Hold dumbbells at your sides, palms forward','Slowly curl the weights up to shoulder height','Squeeze your biceps at the top','Lower back down with control'],'tips':'Keep elbows fixed at your sides. Avoid swinging your body.'},
            {'name':'Leg Press','sets':3,'reps':12,'muscle':'Quadriceps','calories':120,'duration':15,
             'how_to':['Sit in the leg press machine','Place feet hip-width apart on the platform','Release the safety handles','Lower the weight until knees reach 90°','Push through your heels back to start'],'tips':'Never lock your knees at the top. Keep your lower back flat.'},
            {'name':'Chest Press Machine','sets':3,'reps':10,'muscle':'Chest','calories':100,'duration':12,
             'how_to':['Adjust the seat so handles are at chest level','Grip the handles, elbows at 90°','Press forward until arms are nearly straight','Control the weight back slowly','Keep your back flat against the pad'],'tips':'Exhale as you push. Inhale as you return.'},
            {'name':'Cable Row','sets':3,'reps':12,'muscle':'Back','calories':90,'duration':12,
             'how_to':['Sit at the cable row station','Grab the handle with both hands','Keep your back straight and chest up','Pull the handle to your lower chest','Slowly extend arms back to start'],'tips':'Squeeze your shoulder blades together at the peak contraction.'},
            {'name':'Shoulder Press Machine','sets':3,'reps':10,'muscle':'Shoulders','calories':85,'duration':10,
             'how_to':['Adjust seat so handles are at shoulder height','Grip handles with palms facing forward','Press upward until arms are fully extended','Lower with control to starting position','Keep core tight throughout'],'tips':'Do not arch your lower back. Keep feet flat on the floor.'},
        ],
        'home': [
            {'name':'Knee Push-ups','sets':3,'reps':10,'muscle':'Chest','calories':60,'duration':10,
             'how_to':['Start on hands and knees','Walk hands forward until body forms a diagonal line','Lower chest to floor by bending elbows','Push back up to start','Keep core engaged throughout'],'tips':'Keep your body straight from knees to head. Avoid sagging hips.'},
            {'name':'Wall Squats','sets':3,'reps':15,'muscle':'Quadriceps','calories':70,'duration':10,
             'how_to':['Stand with back flat against a wall','Slide down until thighs are parallel to floor','Hold this position for required time','Push through heels to return to standing','Keep feet hip-width apart'],'tips':'Your knees should be directly above your ankles, not over your toes.'},
            {'name':'Glute Bridges','sets':3,'reps':15,'muscle':'Glutes','calories':65,'duration':10,
             'how_to':['Lie on your back, knees bent, feet flat','Place arms at your sides','Drive your hips up by squeezing your glutes','Your body should form a straight line','Hold for 1-2 seconds, then lower'],'tips':'Press through your heels, not your toes. Squeeze at the top.'},
            {'name':'Plank Hold','sets':3,'reps':'30 sec','muscle':'Core','calories':40,'duration':8,
             'how_to':['Start in push-up position on forearms','Keep body in a straight line head to heels','Engage your core and squeeze glutes','Keep hips level — not too high or low','Breathe steadily throughout'],'tips':'If form breaks, stop and rest. Quality over duration.'},
            {'name':'Bird Dog','sets':3,'reps':10,'muscle':'Core/Back','calories':45,'duration':8,
             'how_to':['Start on all fours, hands under shoulders','Extend opposite arm and leg simultaneously','Hold for 2 seconds at full extension','Return to start and repeat on other side','Keep your hips square to the floor'],'tips':'Move slowly and with control. Avoid rotating your hips.'},
        ],
        'yoga': [
            {'name':"Child's Pose",'sets':1,'reps':'2 min','muscle':'Back/Hips','calories':15,'duration':5,
             'how_to':["Start on hands and knees","Sit your hips back to your heels","Extend arms forward on the mat","Rest your forehead on the mat","Breathe deeply and relax your whole body"],'tips':'Widen your knees if you feel tension in hips. This is a resting pose — be gentle.'},
            {'name':'Downward Dog','sets':3,'reps':'30 sec','muscle':'Full Body','calories':35,'duration':8,
             'how_to':['Start on hands and knees','Tuck toes and lift hips up and back','Form an inverted V-shape with your body','Press heels toward the floor','Keep arms straight and head between arms'],'tips':'Bend your knees if hamstrings are tight. Pedal your feet to warm up.'},
            {'name':'Mountain Pose','sets':1,'reps':'2 min','muscle':'Posture','calories':20,'duration':5,
             'how_to':['Stand with feet together or hip-width apart','Ground through all four corners of your feet','Lengthen your spine and lift your chest','Arms by your sides, palms facing forward','Breathe deeply and find your center'],'tips':'This is the foundation of all standing poses. Focus on alignment.'},
            {'name':'Cat-Cow Stretch','sets':3,'reps':10,'muscle':'Spine','calories':25,'duration':6,
             'how_to':['Start on all fours, neutral spine','Inhale: drop belly, lift chest and tailbone (Cow)','Exhale: round spine, tuck chin and pelvis (Cat)','Move slowly and link breath to movement','Repeat in a fluid, continuous motion'],'tips':'Let your breath lead the movement. Never force the stretch.'},
            {'name':'Seated Forward Fold','sets':2,'reps':'1 min','muscle':'Hamstrings','calories':20,'duration':6,
             'how_to':['Sit on the floor with legs extended','Flex your feet, pressing through heels','Inhale and lengthen your spine','Exhale and hinge forward from the hips','Hold your feet or shins, relax your head'],'tips':'The goal is a long spine, not touching your toes. Never round aggressively.'},
        ]
    },
    'intermediate': {
        'gym': [
            {'name':'Barbell Squat','sets':4,'reps':10,'muscle':'Full Legs','calories':180,'duration':18,
             'how_to':['Stand with bar on upper traps, feet shoulder-width','Brace your core and take a deep breath','Sit back and down, keeping chest up','Thighs parallel or below parallel at bottom','Drive through heels to stand up fully'],'tips':'Keep your knees tracking over your toes. Chest stays proud throughout.'},
            {'name':'Bench Press','sets':4,'reps':8,'muscle':'Chest','calories':150,'duration':15,
             'how_to':['Lie on bench with eyes under the bar','Grip slightly wider than shoulder-width','Unrack and lower bar to lower chest','Touch chest lightly, then press back up','Keep shoulder blades pinched and feet flat'],'tips':'Arch your upper back slightly for power. Never bounce the bar.'},
            {'name':'Deadlift','sets':3,'reps':8,'muscle':'Full Body','calories':200,'duration':15,
             'how_to':['Stand with bar over mid-foot','Hip-width stance, grip just outside legs','Hinge at hips, keep back flat','Drive floor away, keep bar against legs','Lock out hips and knees at top'],'tips':'The bar should drag up your shins. If it drifts forward, you lose power.'},
            {'name':'Pull-ups','sets':3,'reps':8,'muscle':'Back/Biceps','calories':120,'duration':12,
             'how_to':['Hang from bar with overhand grip','Hands slightly wider than shoulders','Pull elbows down toward your hips','Chin clears the bar at the top','Lower fully with control — do not drop'],'tips':'Engage your lats by thinking "pull the bar to your chest" not "pull yourself up".'},
            {'name':'Overhead Press','sets':4,'reps':8,'muscle':'Shoulders','calories':130,'duration':12,
             'how_to':['Stand with bar at shoulder height','Grip just outside shoulder-width','Brace core, press bar directly overhead','Bar travels in a vertical path','Lower back to clavicles with control'],'tips':'Move your head back slightly as the bar passes your face, then forward again.'},
        ],
        'home': [
            {'name':'Push-ups','sets':4,'reps':15,'muscle':'Chest/Triceps','calories':100,'duration':12,
             'how_to':['Start in high plank, hands shoulder-width','Keep body straight head to heels','Lower chest to 1 inch from floor','Push explosively back to start','Breathe in down, out up'],'tips':'Elbows should go back at 45°, not flaring out to sides.'},
            {'name':'Jump Squats','sets':3,'reps':15,'muscle':'Legs/Cardio','calories':140,'duration':10,
             'how_to':['Stand feet shoulder-width apart','Squat down to 90° position','Explode upward, leaving the ground','Land softly with bent knees','Absorb impact and go directly into next rep'],'tips':'Land quietly — loud landings mean poor shock absorption. Use your whole foot.'},
            {'name':'Burpees','sets':3,'reps':10,'muscle':'Full Body','calories':160,'duration':10,
             'how_to':['Stand tall to begin','Drop hands to floor, jump feet back to plank','Perform a push-up (optional)','Jump feet back to hands','Jump explosively, clapping overhead'],'tips':'Move at a sustainable pace. Speed comes with practice.'},
            {'name':'Mountain Climbers','sets':3,'reps':'30 sec','muscle':'Core/Cardio','calories':120,'duration':8,
             'how_to':['Start in high plank position','Drive one knee toward chest','Quickly switch legs in a running motion','Keep hips level — do not bounce them','Increase speed for more cardio intensity'],'tips':'The faster you go, the more cardio benefit. Slower = more core work.'},
            {'name':'Pistol Squat Assist','sets':3,'reps':8,'muscle':'Legs','calories':110,'duration':10,
             'how_to':['Stand near a wall or doorframe for support','Extend one leg forward','Slowly lower on your standing leg','Go as deep as you can with good form','Push through heel to return up'],'tips':'Use as little support as possible. Work toward releasing the wall.'},
        ],
        'yoga': [
            {'name':'Warrior I','sets':2,'reps':'45 sec','muscle':'Legs/Core','calories':50,'duration':8,
             'how_to':['Step one foot back into a wide lunge','Back foot turned out 45°','Front knee directly over ankle','Raise arms overhead, palms facing','Square hips toward front of mat'],'tips':'Imagine your hips are headlights both pointing forward. Sink lower over time.'},
            {'name':'Warrior II','sets':2,'reps':'45 sec','muscle':'Full Body','calories':55,'duration':8,
             'how_to':['From Warrior I, open hips to the side','Arms extend out parallel to the floor','Gaze over front middle finger','Front thigh parallel to the floor','Keep back arm strong and active'],'tips':'Do not let your front knee collapse inward. Press it toward your little toe.'},
            {'name':'Tree Pose','sets':2,'reps':'1 min','muscle':'Balance','calories':30,'duration':6,
             'how_to':['Stand tall on one foot','Place sole of other foot on inner thigh or calf','Never on the knee joint','Bring hands to prayer or overhead','Find a fixed gaze point (drishti)'],'tips':'If you fall, just try again. Balance improves with a soft gaze, not a hard stare.'},
            {'name':'Triangle Pose','sets':2,'reps':'45 sec','muscle':'Side Body','calories':45,'duration':8,
             'how_to':['Stand with feet wide apart','Turn front foot out 90°','Reach forward then down to front shin or block','Top arm reaches to the sky','Open chest to side, gaze up'],'tips':'Prioritize opening the chest over reaching the floor. Use a block if needed.'},
            {'name':'Boat Pose','sets':3,'reps':'30 sec','muscle':'Core','calories':60,'duration':8,
             'how_to':['Sit with knees bent, feet flat','Lean back slightly, lift feet off floor','Shins parallel to the floor','Extend arms forward parallel to ground','For advanced: straighten legs to a V-shape'],'tips':'Keep your spine long. If your back rounds severely, keep knees bent.'},
        ]
    },
    'pro': {
        'gym': [
            {'name':'Barbell Back Squat','sets':5,'reps':5,'muscle':'Full Legs','calories':250,'duration':20,
             'how_to':['Load heavy bar on upper traps','Wider stance for heavy loads','Brace maximally before unracking','Controlled descent over 3 seconds','Explosive drive out of the hole'],'tips':'At this weight, a missed brace can cause injury. Never compromise setup.'},
            {'name':'Weighted Pull-ups','sets':4,'reps':6,'muscle':'Back','calories':180,'duration':15,
             'how_to':['Add weight via belt or vest','Dead hang to full extension start','Pull explosively until chin clears bar','Hold for 1 second at top','Lower with 3-second negative'],'tips':'The negative (lowering) phase builds immense strength. Do not skip it.'},
            {'name':'Romanian Deadlift','sets':4,'reps':8,'muscle':'Hamstrings','calories':220,'duration':15,
             'how_to':['Hold loaded barbell at hip height','Hinge at hips, pushing them back','Lower bar along thighs to mid-shin','Feel a deep hamstring stretch','Drive hips forward to return to top'],'tips':'This is a hinge, not a squat. Knees have only a slight bend throughout.'},
            {'name':'Incline Dumbbell Press','sets':4,'reps':8,'muscle':'Upper Chest','calories':170,'duration':15,
             'how_to':['Set bench to 30-45° incline','Start with dumbbells at chest level','Press up and slightly inward','Do not lock elbows at top','Lower with control, feeling the stretch'],'tips':'Incline hits the clavicular head of chest that flat bench misses.'},
            {'name':'Barbell Row','sets':4,'reps':8,'muscle':'Back','calories':190,'duration':15,
             'how_to':['Hinge forward 45°, bar hanging from hands','Brace core hard','Drive elbows up and back','Bar touches lower chest/upper abs','Lower with 2-second control'],'tips':'Think of it as a rowing motion. Elbows lead, not wrists.'},
        ],
        'home': [
            {'name':'One-Arm Push-ups','sets':4,'reps':8,'muscle':'Chest','calories':160,'duration':12,
             'how_to':['Start in push-up position','Move one hand to center of chest','Place other arm behind your back','Lower chest while resisting rotation','Press back up — keep body square'],'tips':'Practice with feet wider for more stability. Rotate in the direction of your working arm.'},
            {'name':'Pistol Squats','sets':4,'reps':8,'muscle':'Legs','calories':180,'duration':12,
             'how_to':['Stand on one leg, other leg extended forward','Arms forward for counterbalance','Slowly lower to full squat on one leg','Keep heel on floor throughout','Stand back up with control'],'tips':'Full ROM pistol squats require tremendous ankle mobility. Work on stretching.'},
            {'name':'Handstand Push-ups','sets':3,'reps':6,'muscle':'Shoulders','calories':150,'duration':12,
             'how_to':['Kick up to handstand against a wall','Hands shoulder-width from wall','Lower head toward ground','Elbows track slightly forward','Press back to full handstand'],'tips':'Build with pike push-ups first. Always have a mat. Practice wall walks for warm-up.'},
            {'name':'Dragon Flag','sets':3,'reps':5,'muscle':'Core','calories':140,'duration':10,
             'how_to':['Lie on bench, grip behind head','Raise legs and hips as a rigid plank','Lower body in one rigid unit','Stop just above the bench surface','Raise back to start position'],'tips':'The body must stay rigid — no sagging hips. This is Bruce Lee level core work.'},
            {'name':'Plyometric Burpees','sets':4,'reps':15,'muscle':'Full Body','calories':220,'duration':12,
             'how_to':['Begin standing','Drop to plank, perform explosive push-up','Jump feet to hands','Jump as high as possible, tuck knees','Land softly and immediately repeat'],'tips':'The goal is explosive power. If speed drops significantly, rest briefly.'},
        ],
        'yoga': [
            {'name':'Crow Pose','sets':3,'reps':'30 sec','muscle':'Arms/Core','calories':80,'duration':10,
             'how_to':['Squat with feet together','Plant hands shoulder-width apart','Lean forward onto hands','Lift one foot then the other off the mat','Balance with bent arms, core tight'],'tips':'Look forward, not down. Place a pillow in front in case you tip over.'},
            {'name':'Headstand','sets':2,'reps':'2 min','muscle':'Full Body','calories':90,'duration':12,
             'how_to':['Interlace fingers, crown of head on mat','Walk feet in close to hips','Lift hips above shoulders','Slowly raise legs to vertical','Keep core tight, breathe steadily'],'tips':'Use a wall until fully confident. Never kick up forcefully. Build with tripod headstand first.'},
            {'name':'Wheel Pose','sets':3,'reps':'45 sec','muscle':'Spine/Chest','calories':70,'duration':10,
             'how_to':['Lie on back, knees bent, feet flat','Place hands by ears, fingers toward shoulders','Press up simultaneously with arms and legs','Straighten arms, open chest fully','Breathe deeply in the pose'],'tips':'Warm up extensively. Never force wheel — work up through bridge pose first.'},
            {'name':'Flying Pigeon','sets':2,'reps':'30 sec','muscle':'Balance','calories':75,'duration':10,
             'how_to':['Stand on one leg','Cross other ankle above knee (figure 4)','Bend standing leg, lean forward','Hook crossed foot on upper arm','Lean forward until back foot lifts'],'tips':'This is an advanced pose. Work with pigeon pose on the mat first.'},
            {'name':'Eight-Angle Pose','sets':2,'reps':'30 sec','muscle':'Arms/Core','calories':85,'duration':10,
             'how_to':['Sit on floor, extend legs to side','Thread one arm under bent knee','Place both hands flat on floor','Lean forward, hooking legs on arm','Press up, extending legs to one side'],'tips':'Requires significant wrist and core strength. Build with side crow first.'},
        ]
    }
}

DIET_PLANS = {
    'weight_loss': {
        'calories': 1500,
        'breakfast': ['Oatmeal with berries (300 cal)', 'Green smoothie with spinach & banana (250 cal)', 'Boiled eggs with whole wheat toast (280 cal)'],
        'lunch': ['Grilled chicken salad (400 cal)', 'Quinoa with roasted vegetables (380 cal)', 'Lentil soup with brown rice (350 cal)'],
        'dinner': ['Baked salmon with steamed broccoli (420 cal)', 'Turkey stir-fry with vegetables (380 cal)', 'Tofu & vegetable curry (360 cal)'],
        'snacks': ['Apple with almond butter (150 cal)', 'Greek yogurt with honey (120 cal)', 'Handful of mixed nuts (160 cal)'],
        'tips': ['Drink 8+ glasses of water daily', 'Avoid processed foods', 'Eat slowly and mindfully', 'Avoid eating after 8 PM']
    },
    'muscle_gain': {
        'calories': 3000,
        'breakfast': ['4 scrambled eggs + oats + banana (650 cal)', 'Protein pancakes with peanut butter (580 cal)', 'Greek yogurt parfait with granola (520 cal)'],
        'lunch': ['Chicken breast + brown rice + vegetables (750 cal)', 'Beef patty + sweet potato + salad (720 cal)', 'Tuna sandwich on whole grain with avocado (680 cal)'],
        'dinner': ['Steak + baked potato + vegetables (900 cal)', 'Salmon + quinoa + broccoli (820 cal)', 'Chicken thighs + pasta + sauce (870 cal)'],
        'snacks': ['Protein shake with milk (300 cal)', 'Cottage cheese with pineapple (200 cal)', 'Peanut butter on rice cakes (250 cal)'],
        'tips': ['Eat every 3-4 hours', 'Consume protein within 30 min post-workout', 'Track your macros', 'Sleep 8+ hours for recovery']
    },
    'maintenance': {
        'calories': 2200,
        'breakfast': ['Whole grain toast + avocado + eggs (450 cal)', 'Muesli with milk and fruit (420 cal)', 'Smoothie bowl with toppings (400 cal)'],
        'lunch': ['Mediterranean wrap with hummus (550 cal)', 'Grain bowl with roasted chickpeas (520 cal)', 'Vegetable pasta with olive oil (500 cal)'],
        'dinner': ['Grilled fish + roasted vegetables + rice (680 cal)', 'Chicken stir-fry + noodles (650 cal)', 'Vegetable curry + naan bread (620 cal)'],
        'snacks': ['Fruit and nut mix (180 cal)', 'Hummus with carrots (120 cal)', 'Dark chocolate with almonds (200 cal)'],
        'tips': ['Balance all macronutrients', 'Include colorful vegetables', 'Stay consistent with meal times', 'Limit sugary drinks']
    }
}

MOOD_WORKOUTS = {
    'stressed': {'icon':'😓','title':'Stress Relief','description':'Calm your mind',
        'exercises':['10 min walking','Deep breathing (5 min)','Gentle yoga (15 min)','Light stretching (10 min)','Meditation (10 min)'],'calories':150},
    'energetic': {'icon':'💪','title':'High Energy HIIT','description':'Channel that energy',
        'exercises':['Jump squats 4x15','Burpees 4x12','High knees 3x45sec','Box jumps 3x10','Sprint intervals 5x30sec'],'calories':450},
    'lazy': {'icon':'😴','title':'Easy Movement','description':'Light movement to start',
        'exercises':['5 min slow walk','Gentle neck rolls','Calf raises 2x20','Seated leg lifts 2x15','Arm circles 2x30sec'],'calories':80},
    'happy': {'icon':'😄','title':'Dance & Cardio','description':'Keep the good vibes',
        'exercises':['Zumba warm-up (10 min)','Jump rope 3x2min','Dance freestyle (15 min)','Jumping jacks 3x30','Cool down stretch (10 min)'],'calories':350},
    'focused': {'icon':'🧠','title':'Strength Training','description':'Use that focus',
        'exercises':['Barbell squat 4x8','Bench press 4x8','Deadlift 3x6','Pull-ups 3x8','Core circuit 3x'],'calories':400},
}

CALORIE_BURN = {
    'Running':600,'Walking':250,'Cycling':450,'Swimming':500,
    'Jump Rope':700,'Yoga':200,'Weight Training':350,'HIIT':600,
    'Dancing':380,'Boxing':550,'Basketball':480,'Football':520,
}

# ─── HELPERS ────────────────────────────────────────────────────────────────

def calculate_bmi(weight, height):
    h = height / 100
    bmi = weight / (h * h)
    if bmi < 18.5: cat, col = 'Underweight', '#3498db'
    elif bmi < 25: cat, col = 'Normal', '#2ecc71'
    elif bmi < 30: cat, col = 'Overweight', '#f39c12'
    else: cat, col = 'Obese', '#e74c3c'
    return round(bmi, 1), cat, col

def get_user(username):
    if db is not None: return db.users.find_one({'username': username})
    return next((u for u in memory_db['users'] if u['username'] == username), None)

def save_user(u):
    if db is not None: db.users.insert_one(u)
    else: memory_db['users'].append(u)

def update_user(username, data):
    if db is not None: db.users.update_one({'username': username}, {'$set': data})
    else:
        for u in memory_db['users']:
            if u['username'] == username: u.update(data); break

def get_all_users():
    if db is not None: return list(db.users.find({}, {'password': 0}))
    return list(memory_db['users'])

def log_exercise(username, data):
    log = {'username': username, 'date': str(date.today()), **data}
    if db is not None: db.exercise_logs.insert_one(log)
    else: memory_db['exercise_logs'].append(log)

def get_user_logs(username):
    if db is not None: return list(db.exercise_logs.find({'username': username}).sort('date', -1).limit(10))
    return [l for l in memory_db['exercise_logs'] if l['username'] == username][-10:]

def get_period_phase(last_period_date, cycle_length=28):
    try:
        last = datetime.strptime(last_period_date, '%Y-%m-%d').date()
        today = date.today()
        days_since = (today - last).days
        day_in_cycle = days_since % cycle_length
        next_period = last + timedelta(days=cycle_length * ((days_since // cycle_length) + 1))
        days_to_next = (next_period - today).days

        if day_in_cycle < 6:
            phase = 'Menstrual'
            phase_desc = 'Your period phase — rest and gentle movement'
            phase_color = '#e91e8c'
            phase_icon = '🔴'
            workout_tip = 'Focus on gentle yoga, walking, and deep breathing. Avoid intense workouts.'
        elif day_in_cycle < 14:
            phase = 'Follicular'
            phase_desc = 'Energy rising — great for trying new workouts!'
            phase_color = '#3498db'
            phase_icon = '💙'
            workout_tip = 'Your strength and endurance peak here. Try strength training and cardio.'
        elif day_in_cycle < 17:
            phase = 'Ovulation'
            phase_desc = 'Peak energy — push your limits!'
            phase_color = '#2ecc71'
            phase_icon = '🟢'
            workout_tip = 'Maximum performance window. HIIT, heavy lifting, and competitive sports.'
        else:
            phase = 'Luteal'
            phase_desc = 'Winding down — listen to your body'
            phase_color = '#f39c12'
            phase_icon = '🟡'
            workout_tip = 'Energy decreasing. Moderate cardio, pilates, and lighter weights work best.'

        return {
            'phase': phase,
            'phase_desc': phase_desc,
            'phase_color': phase_color,
            'phase_icon': phase_icon,
            'day_in_cycle': day_in_cycle + 1,
            'cycle_length': cycle_length,
            'next_period': str(next_period),
            'days_to_next': days_to_next,
            'workout_tip': workout_tip,
            'progress_pct': int((day_in_cycle / cycle_length) * 100)
        }
    except:
        return None

# ─── ROUTES ─────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        if get_user(username):
            flash('Username already exists!', 'error')
            return render_template('register.html')
        weight = float(request.form['weight'])
        height = float(request.form['height'])
        age = int(request.form['age'])
        goal = request.form['goal']
        bmi, bmi_cat, _ = calculate_bmi(weight, height)
        level = 'beginner' if (bmi > 30 or bmi < 17 or age > 60 or goal == 'beginner') else ('pro' if goal == 'pro' else 'intermediate')
        user = {
            'username': username,
            'password': generate_password_hash(request.form['password']),
            'name': request.form['name'].strip(),
            'age': age, 'gender': request.form['gender'],
            'height': height, 'weight': weight, 'goal': goal,
            'health_condition': request.form.get('health_condition', 'none'),
            'phone': request.form.get('phone', ''),
            'bmi': bmi, 'bmi_category': bmi_cat,
            'fitness_level': level,
            'points': 0, 'level': 1, 'workouts_done': 0,
            'membership': request.form.get('membership', 'basic'),
            'membership_expiry': str(date.today() + timedelta(days=30)),
            'last_period': request.form.get('last_period', ''),
            'cycle_length': int(request.form.get('cycle_length', 28)),
            'is_admin': False, 'joined': str(date.today()),
            'attendance': []
        }
        save_user(user)
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        user = get_user(username)
        if user and check_password_hash(user['password'], request.form['password']):
            session['username'] = username
            session['name'] = user['name']
            session['is_admin'] = user.get('is_admin', False)
            session['gender'] = user.get('gender', '')
            return redirect(url_for('admin_dashboard') if user.get('is_admin') else url_for('dashboard'))
        flash('Invalid credentials!', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session: return redirect(url_for('login'))
    user = get_user(session['username'])
    logs = get_user_logs(session['username'])
    period_info = None
    if user.get('gender') == 'female' and user.get('last_period'):
        period_info = get_period_phase(user['last_period'], user.get('cycle_length', 28))
    return render_template('dashboard.html', user=user, logs=logs,
        total_calories=sum(l.get('calories', 0) for l in logs),
        period_info=period_info)

@app.route('/workout')
def workout():
    if 'username' not in session: return redirect(url_for('login'))
    user = get_user(session['username'])
    level = user.get('fitness_level', 'beginner')
    wtype = request.args.get('type', 'gym')
    exercises = EXERCISES.get(level, {}).get(wtype, [])
    return render_template('workout.html', user=user, exercises=exercises, workout_type=wtype, level=level)

@app.route('/exercise/<name>')
def exercise_detail(name):
    if 'username' not in session: return redirect(url_for('login'))
    user = get_user(session['username'])
    level = user.get('fitness_level', 'beginner')
    ex = None
    for wtype in ['gym', 'home', 'yoga']:
        for e in EXERCISES.get(level, {}).get(wtype, []):
            if e['name'] == name:
                ex = e
                break
    if not ex:
        return redirect(url_for('workout'))
    return render_template('exercise_detail.html', user=user, exercise=ex)

@app.route('/log_workout', methods=['POST'])
def log_workout():
    if 'username' not in session: return jsonify({'error': 'Not logged in'}), 401
    data = request.json
    log_exercise(session['username'], data)
    points = data.get('calories', 50) // 10
    user = get_user(session['username'])
    new_points = user.get('points', 0) + points
    new_level = min(10, 1 + new_points // 100)
    update_user(session['username'], {'points': new_points, 'workouts_done': user.get('workouts_done', 0) + 1, 'level': new_level})
    return jsonify({'points': points, 'total_points': new_points, 'level': new_level})

@app.route('/diet')
def diet():
    if 'username' not in session: return redirect(url_for('login'))
    user = get_user(session['username'])
    goal = request.args.get('goal', user.get('goal', 'maintenance'))
    if goal not in DIET_PLANS: goal = 'maintenance'
    return render_template('diet.html', user=user, plan=DIET_PLANS[goal], goal=goal, all_goals=list(DIET_PLANS.keys()))

@app.route('/mood')
def mood():
    if 'username' not in session: return redirect(url_for('login'))
    user = get_user(session['username'])
    sel = request.args.get('mood')
    return render_template('mood.html', user=user, moods=MOOD_WORKOUTS, selected_mood=sel,
        workout_suggestion=MOOD_WORKOUTS.get(sel) if sel else None)

@app.route('/calories')
def calories():
    if 'username' not in session: return redirect(url_for('login'))
    return render_template('calories.html', user=get_user(session['username']), exercises=list(CALORIE_BURN.keys()))

@app.route('/calculate_calories', methods=['POST'])
def calculate_calories():
    d = request.json
    base = CALORIE_BURN.get(d.get('exercise', 'Walking'), 300)
    cal = int((base / 60) * float(d.get('minutes', 30)) * (float(d.get('weight', 70)) / 70))
    return jsonify({'calories': cal})

@app.route('/women_health')
def women_health():
    if 'username' not in session: return redirect(url_for('login'))
    user = get_user(session['username'])
    if user.get('gender') == 'male': return redirect(url_for('dashboard'))
    period_info = None
    if user.get('last_period'):
        period_info = get_period_phase(user['last_period'], user.get('cycle_length', 28))
    return render_template('women_health.html', user=user, period_info=period_info)

@app.route('/update_period', methods=['POST'])
def update_period():
    if 'username' not in session: return jsonify({'error': 'Not logged in'}), 401
    data = request.json
    update_user(session['username'], {
        'last_period': data.get('last_period'),
        'cycle_length': int(data.get('cycle_length', 28))
    })
    user = get_user(session['username'])
    info = get_period_phase(user['last_period'], user.get('cycle_length', 28))
    return jsonify(info)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'username' not in session: return redirect(url_for('login'))
    user = get_user(session['username'])
    if request.method == 'POST':
        w = float(request.form['weight'])
        h = float(request.form['height'])
        bmi, cat, _ = calculate_bmi(w, h)
        update_user(session['username'], {
            'weight': w, 'height': h, 'bmi': bmi, 'bmi_category': cat,
            'goal': request.form.get('goal', user['goal']),
            'last_period': request.form.get('last_period', user.get('last_period', '')),
            'cycle_length': int(request.form.get('cycle_length', 28))
        })
        flash('Profile updated!', 'success')
        return redirect(url_for('profile'))
    return render_template('profile.html', user=user)

# ─── ADMIN ROUTES ────────────────────────────────────────────────────────────

@app.route('/admin')
def admin_dashboard():
    if 'username' not in session or not session.get('is_admin'): return redirect(url_for('login'))
    users = get_all_users()
    non_admins = [u for u in users if not u.get('is_admin')]
    today = str(date.today())
    # Monthly revenue mock
    monthly_revenue = sum(500 if u.get('membership') == 'premium' else (300 if u.get('membership') == 'standard' else 100) for u in non_admins)
    today = str(date.today())
    return render_template('admin.html', today=today,
        users=non_admins,
        total_users=len(non_admins),
        new_today=len([u for u in non_admins if u.get('joined') == today]),
        active_trainers=3,
        today_bookings=random.randint(5, 20),
        monthly_revenue=monthly_revenue,
        total_workouts=sum(u.get('workouts_done', 0) for u in non_admins),
        avg_bmi=round(sum(u.get('bmi', 22) for u in non_admins) / max(len(non_admins), 1), 1)
    )

@app.route('/admin/add_member', methods=['POST'])
def admin_add_member():
    if not session.get('is_admin'): return jsonify({'error': 'Unauthorized'}), 403
    data = request.json
    if get_user(data['username']):
        return jsonify({'error': 'Username exists'}), 400
    w, h = float(data.get('weight', 70)), float(data.get('height', 170))
    bmi, cat, _ = calculate_bmi(w, h)
    user = {
        'username': data['username'],
        'password': generate_password_hash(data.get('password', 'gym123')),
        'name': data['name'], 'age': int(data.get('age', 25)),
        'gender': data.get('gender', 'male'), 'height': h, 'weight': w,
        'goal': data.get('goal', 'maintenance'), 'health_condition': 'none',
        'phone': data.get('phone', ''), 'bmi': bmi, 'bmi_category': cat,
        'fitness_level': 'beginner', 'points': 0, 'level': 1, 'workouts_done': 0,
        'membership': data.get('membership', 'basic'),
        'membership_expiry': str(date.today() + timedelta(days=30)),
        'last_period': '', 'cycle_length': 28,
        'is_admin': False, 'joined': str(date.today()), 'attendance': []
    }
    save_user(user)
    return jsonify({'success': True})

@app.route('/admin/edit_member', methods=['POST'])
def admin_edit_member():
    if not session.get('is_admin'): return jsonify({'error': 'Unauthorized'}), 403
    data = request.json
    username = data.pop('username', None)
    if not username: return jsonify({'error': 'No username'}), 400
    update_user(username, data)
    return jsonify({'success': True})

@app.route('/admin/delete_user/<username>', methods=['POST'])
def delete_user(username):
    if not session.get('is_admin'): return jsonify({'error': 'Unauthorized'}), 403
    if db is not None: db.users.delete_one({'username': username})
    else: memory_db['users'] = [u for u in memory_db['users'] if u['username'] != username]
    return jsonify({'success': True})

@app.route('/admin/mark_attendance', methods=['POST'])
def mark_attendance():
    if not session.get('is_admin'): return jsonify({'error': 'Unauthorized'}), 403
    data = request.json
    today = str(date.today())
    user = get_user(data['username'])
    if not user: return jsonify({'error': 'User not found'}), 404
    att = user.get('attendance', [])
    if today not in att:
        att.append(today)
        update_user(data['username'], {'attendance': att})
    return jsonify({'success': True, 'total': len(att)})

@app.route('/admin/get_member/<username>')
def get_member(username):
    if not session.get('is_admin'): return jsonify({'error': 'Unauthorized'}), 403
    user = get_user(username)
    if not user: return jsonify({'error': 'Not found'}), 404
    safe = {k: v for k, v in user.items() if k not in ['password', '_id']}
    return jsonify(safe)

@app.route('/setup_admin')
def setup_admin():
    if get_user('admin'): return 'Admin exists. <a href="/login">Login</a>'
    save_user({
        'username': 'admin', 'password': generate_password_hash('admin123'),
        'name': 'Administrator', 'age': 30, 'gender': 'other',
        'height': 170, 'weight': 70, 'goal': 'maintenance',
        'health_condition': 'none', 'phone': '', 'bmi': 24.2, 'bmi_category': 'Normal',
        'fitness_level': 'intermediate', 'points': 9999, 'level': 10,
        'workouts_done': 0, 'membership': 'admin',
        'membership_expiry': '2099-12-31', 'last_period': '', 'cycle_length': 28,
        'is_admin': True, 'joined': str(date.today()), 'attendance': []
    })
    return 'Admin created! <br>Username: <b>admin</b><br>Password: <b>admin123</b><br><a href="/login">Login Now</a>'

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')
