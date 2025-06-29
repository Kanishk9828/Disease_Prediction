import pandas as pd
import numpy as np
import pickle
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout

# -------------------------------
# 🔹 Load & Preprocess Data
# -------------------------------

print("🔍 Loading datasets...")
severity_df = pd.read_csv("Symptom-severity.csv")
dataset_df = pd.read_csv("dataset.csv")

# Normalize symptom names
severity_df['Symptom'] = severity_df['Symptom'].str.strip().str.lower().str.replace(' ', '_')
dataset_df.fillna("", inplace=True)

data = []
labels = []

for _, row in dataset_df.iterrows():
    symptoms = [
        str(row[f"Symptom_{i}"]).strip().lower().replace(' ', '_')
        for i in range(1, 18)
        if row[f"Symptom_{i}"] and str(row[f"Symptom_{i}"]).strip()
    ]
    data.append(symptoms)
    labels.append(row['Disease'])

print("✅ Data cleaned.")

# -------------------------------
# 🔹 Encode Symptoms & Labels
# -------------------------------

mlb = MultiLabelBinarizer()
data_encoded = mlb.fit_transform(data)

disease_classes = sorted(set(labels))
disease_map = {d: i for i, d in enumerate(disease_classes)}
labels_encoded = np.array([disease_map[d] for d in labels])

# -------------------------------
# 🔹 Train the Model
# -------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    data_encoded, labels_encoded, test_size=0.2, random_state=42
)

model = Sequential([
    Dense(128, activation='relu', input_shape=(X_train.shape[1],)),
    Dropout(0.3),
    Dense(64, activation='relu'),
    Dropout(0.2),
    Dense(len(disease_classes), activation='softmax')
])

model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

print("🚀 Training the model...")
model.fit(X_train, y_train, epochs=50, batch_size=16, validation_data=(X_test, y_test))
print("✅ Model training completed.")

# -------------------------------
# 💾 Export the Model & Encoders
# -------------------------------

print("📦 Saving model and encoders...")

model.save("models/disease_prediction_model.h5")

with open("models/mlb.pkl", "wb") as f:
    pickle.dump(mlb, f)

with open("models/disease_map.pkl", "wb") as f:
    pickle.dump(disease_classes, f)

print("✅ Exported model to: models/")
