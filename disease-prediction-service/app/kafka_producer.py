from kafka import KafkaProducer
import json

# Kafka Producer setup
producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

def publish_prediction_event(disease: str, symptoms: list[str], description: str, precautions: list[str]):
    event_data = {
        "event": "disease_predicted",
        "data": {
            "disease": disease,
            "symptoms": symptoms,
            "description": description,
            "precautions": precautions
        }
    }
    producer.send("disease.predicted", event_data)
    print(f"📤 Sent Kafka event: disease.predicted -> {event_data}")
