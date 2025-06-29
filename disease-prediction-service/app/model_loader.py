import pickle
import pandas as pd
from tensorflow.keras.models import load_model

# Load model
model = load_model("data/models/disease_prediction_model.h5")

# Load encoders
with open("data/models/mlb.pkl", "rb") as f:
    mlb = pickle.load(f)

with open("data/models/disease_map.pkl", "rb") as f:
    disease_classes = pickle.load(f)

# Load CSV data
description_df = pd.read_csv("data/symptom_Description.csv")
precaution_df = pd.read_csv("data/symptom_precaution.csv")
