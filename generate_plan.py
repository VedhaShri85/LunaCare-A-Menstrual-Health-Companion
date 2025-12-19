# generate_plan.py
import pandas as pd
from datetime import datetime

DATA_PATH = "menstrual_dataset.csv"

def load_dataset(path=DATA_PATH):
    df = pd.read_csv(path)
    # basic validation
    required = {"phase","day","symptom","problem","bmi_category","yoga","breathing","diet"}
    if not required.issubset(set(df.columns)):
        missing = required - set(df.columns)
        raise SystemExit(f"Dataset missing columns: {missing}")
    return df

def bmi_category_from_values(height_cm, weight_kg):
    if height_cm <= 0:
        return "Normal"
    h = height_cm/100
    bmi = weight_kg / (h*h)
    if bmi < 18.5: return "Underweight"
    if bmi < 25: return "Normal"
    if bmi < 30: return "Overweight"
    return "Obese"

def cycle_day_from_last_period(last_period_str):
    last = datetime.strptime(last_period_str, "%Y-%m-%d").date()
    today = datetime.today().date()
    days = (today - last).days
    # normalize to 1..30
    return (days % 30) + 1

def phase_from_day(day):
    if 1 <= day <= 5: return "Menstrual Phase"
    if 6 <= day <= 13: return "Follicular Phase"
    if 14 <= day <= 16: return "Ovulation Phase"
    return "Luteal Phase"

def find_row(df, phase, day, symptom, problem, bmi_cat):
    # Try exact match; if not found, relax matching progressively
    sub = df[
        (df['phase']==phase) &
        (df['day']==day) &
        (df['symptom']==symptom) &
        (df['problem']==problem) &
        (df['bmi_category']==bmi_cat)
    ]
    if not sub.empty:
        return sub.iloc[0]
    # relax: ignore bmi
    sub = df[
        (df['phase']==phase) &
        (df['day']==day) &
        (df['symptom']==symptom) &
        (df['problem']==problem)
    ]
    if not sub.empty:
        return sub.iloc[0]
    # relax: return any row matching phase & day
    sub = df[(df['phase']==phase) & (df['day']==day)]
    if not sub.empty:
        return sub.sample(1).iloc[0]
    # fallback: any row for phase
    sub = df[df['phase']==phase]
    if not sub.empty:
        return sub.sample(1).iloc[0]
    # last fallback: any row
    return df.sample(1).iloc[0]

def generate_plan(last_period_str, height_cm, weight_kg, symptom, problem):
    df = load_dataset()
    bmi_cat = bmi_category_from_values(height_cm, weight_kg)
    start_day = cycle_day_from_last_period(last_period_str)
    plan = []
    for offset in range(30):  # build 30-day plan starting today
        day = ((start_day - 1 + offset) % 30) + 1
        phase = phase_from_day(day)
        row = find_row(df, phase, day, symptom, problem, bmi_cat)
        yoga_list = row['yoga'].split("|")
        # pick up to 2 poses
        yoga_recs = [p.strip() for p in yoga_list][:2]
        plan.append({
            "day_number": day,
            "phase": phase,
            "yoga": yoga_recs,
            "breathing": row['breathing'],
            "diet": row['diet']
        })
    return plan

if __name__ == "__main__":
    # quick manual test values (change to test)
    last_period = input("Enter last period start date (YYYY-MM-DD): ").strip()
    h = float(input("Height cm: "))
    w = float(input("Weight kg: "))
    symptom = input("Symptom (e.g. cramps): ").strip()
    problem = input("Problem (e.g. pcos): ").strip()

    plan = generate_plan(last_period, h, w, symptom, problem)
    for p in plan:
        print(f"Day {p['day_number']} ({p['phase']}): Yoga={p['yoga']}, Breathing={p['breathing']}, Diet={p['diet']}")
