import requests

# URLs of both microservices
PREDICT_URL = "http://localhost:8000/predict"        # Disease Prediction Service
RECOMMEND_URL = "http://localhost:8001/recommend"    # Drug Recommendation Service

# -----------------------------------
# 🔹 STEP 1: Get symptoms from user
# -----------------------------------
print("\n🤒 Welcome to the AI-Powered Health Assistant!")
symptom_input = input("👉 Enter your symptoms (comma-separated):\n> ")
symptoms = [s.strip().lower().replace(" ", "_") for s in symptom_input.split(",") if s.strip()]

if not symptoms:
    print("⚠️ No symptoms entered. Exiting.")
    exit()

print(f"\n🧾 You entered: {symptoms}")

# -----------------------------------
# 🔹 STEP 2: Predict Disease
# -----------------------------------
predict_payload = {"symptoms": symptoms}

try:
    predict_response = requests.post(PREDICT_URL, json=predict_payload)
    predict_response.raise_for_status()
except requests.exceptions.RequestException as e:
    print(f"\n❌ Error calling Disease Prediction Service:\n{e}")
    exit()

predicted = predict_response.json()
disease = predicted["disease"]

print(f"\n✅ Predicted Disease: {disease}")
print(f"📄 Description: {predicted['description']}")
print(f"🩺 Precautions: {', '.join(predicted['precautions'])}")

# -----------------------------------
# 🔹 STEP 3: Recommend Drugs
# -----------------------------------
recommend_payload = {"disease": disease}

try:
    recommend_response = requests.post(RECOMMEND_URL, json=recommend_payload)
    recommend_response.raise_for_status()
except requests.exceptions.RequestException as e:
    print(f"\n❌ Error calling Drug Recommendation Service:\n{e}")
    exit()

recommend_data = recommend_response.json()
print(f"\n💊 Recommended Drugs: {', '.join(recommend_data['drugs'])}")
