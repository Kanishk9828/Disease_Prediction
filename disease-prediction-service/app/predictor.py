import numpy as np
from app.model_loader import model, mlb, disease_classes, description_df, precaution_df

def predict_disease(symptoms: list):
    user_input = mlb.transform([symptoms])
    prediction = model.predict(user_input, verbose=0)
    predicted_disease = disease_classes[np.argmax(prediction)]

    # Description
    desc_row = description_df[description_df['Disease'] == predicted_disease]
    description = desc_row['Description'].values[0] if not desc_row.empty else "No description available."

    # Precautions
    precaution_row = precaution_df[precaution_df['Disease'] == predicted_disease]
    precautions = precaution_row.iloc[:, 1:].values.flatten().tolist() if not precaution_row.empty else []
    precautions = [p for p in precautions if isinstance(p, str)]

    return predicted_disease, description, precautions
