import pandas as pd
import random

# ---------------- Phases ----------------
phases = ["Menstrual Phase", "Follicular Phase", "Ovulation Phase", "Luteal Phase"]

# ---------------- Symptoms, Problems, BMI ----------------
symptoms = ["cramps", "bloating", "fatigue", "mood_swings", "back_pain", "headache"]
problems = ["heavy_cramps", "irregular", "pcos", "none"]
bmi_categories = ["Underweight", "Normal", "Overweight", "Obese"]

# ---------------- Recommendations ----------------
yoga_options = {
    "Menstrual Phase": ["Child’s Pose", "Supta Baddha Konasana", "Legs up the Wall", "Cat-Cow"],
    "Follicular Phase": ["Warrior Pose", "Bridge Pose", "Triangle Pose", "Cobra Pose"],
    "Ovulation Phase": ["Bridge Pose", "Fish Pose", "Tree Pose", "Camel Pose"],
    "Luteal Phase": ["Cat-Cow", "Legs up the Wall", "Seated Forward Bend", "Supine Twist"]
}

breathing_options = {
    "Menstrual Phase": ["Deep Belly Breathing", "Alternate Nostril"],
    "Follicular Phase": ["Kapalabhati", "Box Breathing"],
    "Ovulation Phase": ["Sheetali", "Bhramari"],
    "Luteal Phase": ["Anulom Vilom", "4-7-8 Breathing"]
}

diet_options = {
    "Menstrual Phase": ["Warm ragi porridge", "Ginger tea with porridge", "Steamed vegetables"],
    "Follicular Phase": ["Green gram dosa", "Oats with fruits", "Protein smoothie"],
    "Ovulation Phase": ["Coconut water with salad", "Quinoa salad", "Fruit bowl with nuts"],
    "Luteal Phase": ["Steamed idli + sambar", "Vegetable khichdi", "Light soup with bread"]
}

# ---------------- Generate dataset ----------------
data = []

for phase in phases:
    for symptom in symptoms:
        for problem in problems:
            for bmi in bmi_categories:
                yoga = " | ".join(random.sample(yoga_options[phase], 2))
                breathing = random.choice(breathing_options[phase])
                diet = random.choice(diet_options[phase])
                data.append([phase, symptom, problem, bmi, yoga, breathing, diet])

# ---------------- Create DataFrame & save CSV ----------------
df = pd.DataFrame(data, columns=["phase", "symptom", "problem", "bmi_category", "yoga", "breathing", "diet"])
df.to_csv("menstrual_dataset_full.csv", index=False)

print(f"✅ Full dataset generated: menstrual_dataset_full.csv with {len(df)} rows")
