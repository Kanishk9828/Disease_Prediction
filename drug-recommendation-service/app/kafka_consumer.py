from kafka import KafkaConsumer
import json
import pandas as pd

# Load the drug mapping file
drug_df = pd.read_csv("data/drug_recommendations_formatted.csv")
drug_df["Disease_clean"] = drug_df["Disease"].str.strip().str.lower()

# Initialize Kafka consumer
consumer = KafkaConsumer(
    "disease.predicted",
    bootstrap_servers="localhost:9092",
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    group_id="drug-recommender-group",           # important for consumer identity
    auto_offset_reset="earliest",                # make sure we get old messages
    enable_auto_commit=True
)

print("🩺 Drug Recommendation Consumer is listening...\n")

# Process each incoming Kafka message
for message in consumer:
    print("📦 Message received!")

    data = message.value.get("data", {})

    disease = data.get("disease", "").strip().lower()
    description = data.get("description", "N/A")
    precautions = data.get("precautions", [])
    symptoms = data.get("symptoms", [])

    print("\n🔍 Prediction Event Received:")
    print(f"🧠 Disease: {disease.title()}")
    print(f"📖 Description: {description}")
    print(f"🩺 Precautions: {', '.join(precautions)}")
    print(f"🧪 Symptoms: {', '.join(symptoms)}")

    # Recommend drugs
    match = drug_df[drug_df["Disease_clean"] == disease]

    if match.empty:
        print("❌ No drug recommendation found for this disease.\n")
        continue

    drugs = match.iloc[0, 1:].dropna().tolist()
    print(f"💊 Recommended Drugs: {', '.join(drugs)}\n")
