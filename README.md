# 🏋️ Intelligent Gym & Fitness Management System

A full-stack Flask + MongoDB web application for personalized fitness management.

## 🚀 HOW TO RUN

### Step 1: Install Python dependencies
```bash
pip install flask pymongo werkzeug
```

### Step 2: (Optional) Install MongoDB
- Download from: https://www.mongodb.com/try/download/community
- Start MongoDB: `mongod` (or it runs as a service)
- If MongoDB is NOT installed, the app still works using in-memory storage (data resets on restart)

### Step 3: Run the app
```bash
cd intelligent_gym
python app.py
```

### Step 4: Open in browser
```
http://localhost:5000
```

### Step 5: Create Admin account (one time)
```
http://localhost:5000/setup_admin
```
Admin credentials: **username: admin | password: admin123**

---

## 📁 Project Structure
```
intelligent_gym/
├── app.py              ← Main Flask application
├── requirements.txt    ← Python dependencies
├── README.md           ← This file
└── templates/
    ├── base.html       ← Shared layout & navbar
    ├── index.html      ← Landing page
    ├── register.html   ← User registration
    ├── login.html      ← Login page
    ├── dashboard.html  ← User dashboard
    ├── workout.html    ← Workout plans (gym/home/yoga)
    ├── diet.html       ← Diet plans
    ├── mood.html       ← Mood-based workout selector
    ├── calories.html   ← Calorie burn calculator
    ├── women_health.html ← Women's health & period care
    ├── profile.html    ← User profile & BMI stats
    └── admin.html      ← Admin dashboard
```

## ✨ Features

### For Users:
- 📊 BMI calculation & fitness level categorization (Beginner/Intermediate/Pro)
- 💪 Personalized workout plans (Gym / Home / Yoga)
- 🥗 Diet plans (Weight Loss / Muscle Gain / Maintenance)
- 🎭 Mood-based workout recommendations
- 🔥 Calorie burn estimator (12 exercise types)
- 🌸 Women's health — period-cycle workouts & cramp relief
- 🏆 Gamification — earn points, level up, unlock achievements
- 👤 Profile management

### For Admin:
- 📊 Dashboard with total members, workouts, avg BMI
- 👥 Member management with search & delete
- 📈 Fitness level & goal distribution charts

## 🛠️ Tech Stack
- **Backend**: Python Flask
- **Database**: MongoDB (with in-memory fallback)
- **Frontend**: Jinja2 templates + vanilla CSS/JS
- **Auth**: Werkzeug password hashing + Flask sessions

