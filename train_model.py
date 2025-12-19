import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pickle

print("🔄 Training started...")

# Load dataset
df = pd.read_csv("menstrual_dataset.csv")

# Keep only useful columns
df = df[["symptom", "problem", "phase"]]

# Convert categorical text to numbers
for col in ["symptom", "problem", "phase"]:
    df[col] = df[col].astype("category")

# Store mapping for decoding predictions later
phase_mapping = dict(enumerate(df["phase"].cat.categories))
pickle.dump(phase_mapping, open("phase_mapping.pkl", "wb"))

# Encode for training
df["symptom"] = df["symptom"].cat.codes
df["problem"] = df["problem"].cat.codes
df["phase"] = df["phase"].cat.codes

# Split and train
X = df[["symptom", "problem"]]
y = df["phase"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Save model + feature columns
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(X.columns.tolist(), open("features.pkl", "wb"))

print("✅ Model trained successfully and saved!")
