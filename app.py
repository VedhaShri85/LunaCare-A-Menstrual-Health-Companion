from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ------------------ DATABASE SETUP ------------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///menstrual_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ------------------ DATABASE MODELS ------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(150), nullable=False)

# ------------------ LOAD DATASET ------------------
# Use a relative path for the CSV
df = pd.read_csv("menstrual_dataset_full.csv") 

# Clean column strings
for col in df.columns:
    if df[col].dtype == object or df[col].dtype == "string":
        df[col] = df[col].astype(str).str.strip().str.lower()

# Keep required columns
required_cols = ['phase', 'symptom', 'problem', 'bmi_category', 'yoga', 'breathing', 'diet']
df = df[required_cols]

# ------------------ ROUTES ------------------

# UPDATED: This is now your landing page
@app.route('/')
def home():
    # It now renders your new landing page instead of redirecting to login
    return render_template('landing.html') # CHANGED FILENAME

# ------------------ REGISTER ------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            # You might want to return this error to the template instead
            return render_template('register.html', error="Username already exists!")
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    # Pass an error variable (even if empty) to avoid template errors
    return render_template('register.html', error=None)

# ------------------ LOGIN ------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['username'] = username
            return redirect(url_for('recommendations'))
        else:
            return render_template('login.html', error="Invalid username or password")
    return render_template('login.html', error=None)

# ------------------ RECOMMENDATIONS ------------------
@app.route('/recommendations', methods=['GET', 'POST'])
def recommendations():
    if 'username' not in session:
        return redirect(url_for('login'))

    symptoms = sorted(df['symptom'].unique())
    problems = sorted(df['problem'].unique())

    if request.method == 'POST':
        last_period_date = request.form.get('last_period')
        symptom = request.form.get('symptom', '').strip().lower()
        problem = request.form.get('problem', '').strip().lower()
        height = float(request.form.get('height', 0))
        weight = float(request.form.get('weight', 0))

        # BMI calculation
        bmi = round(weight / ((height / 100) ** 2), 2)
        if bmi < 18.5:
            bmi_category = "Underweight"
        elif 18.5 <= bmi < 24.9:
            bmi_category = "Normal"
        elif 25 <= bmi < 29.9:
            bmi_category = "Overweight"
        else:
            bmi_category = "Obese"

        # Cycle phase detection
        last_date = datetime.strptime(last_period_date, "%Y-%m-%d")
        today = datetime.now()
        day = (today - last_date).days % 30 # Assuming a 30-day average
        
        # Ensure day is at least 1 for logic
        if day == 0:
            day = 30 
            
        if 1 <= day <= 5:
            phase = "menstrual phase"
        elif 6 <= day <= 13:
            phase = "follicular phase"
        elif 14 <= day <= 16:
            phase = "ovulation phase"
        else: # Day 17-30
            phase = "luteal phase"

        # Filter dataset for recommendations
        match = df[
            (df['symptom'] == symptom) &
            (df['problem'] == problem) &
            (df['phase'] == phase)
        ]
        if not match.empty:
            rec = match.sample(1).iloc[0]
        else:
            # A more generic fallback if no match
            fallback_match = df[
                (df['problem'] == problem) &
                (df['phase'] == phase)
            ]
            if not fallback_match.empty:
                 rec = fallback_match.sample(1).iloc[0]
            else:
                # Absolute fallback
                rec = {
                    'yoga': "Child’s Pose",
                    'breathing': "Deep Belly Breathing",
                    'diet': "Light home-cooked meal with vegetables"
                }

        # Next period prediction
        next_period_date = None
        if "irregular" not in problem: # Check if 'irregular' is part of the problem string
            next_period_date = (last_date + timedelta(days=28)).strftime("%Y-%m-%d")

        # Store results in session
        session['result'] = {
            'phase': phase.title(),
            'day': day,
            'bmi': bmi,
            'bmi_category': bmi_category,
            'yoga': rec['yoga'],
            'breathing': rec['breathing'],
            'diet': rec['diet'],
            'next_period_date': next_period_date,
            'problem': problem
        }

        return redirect(url_for('result'))

    return render_template('input.html', symptoms=symptoms, problems=problems)

# ------------------ RESULT ------------------
@app.route('/result')
def result():
    res = session.get('result')
    if not res:
        return redirect(url_for('recommendations'))
    return render_template('result.html', res=res)

# ------------------ LOGOUT ------------------
@app.route('/logout')
def logout():
    session.clear()
    # Send user back to the new landing page on logout
    return redirect(url_for('home'))

# ------------------ MAIN ------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)