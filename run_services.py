import subprocess
import time

print("🚀 Starting Disease Prediction Service on port 8000...")
dp = subprocess.Popen(["uvicorn", "app.main:app", "--port", "8000", "--reload"], cwd="disease-prediction-service")

time.sleep(2)  # Give it a moment before launching the next

print("🚀 Starting Drug Recommendation Service on port 8001...")
dr = subprocess.Popen(["uvicorn", "app.main:app", "--port", "8001", "--reload"], cwd="drug-recommendation-service")

print("✅ Both services are running!")
print("🌐 Visit: http://localhost:8000/docs and http://localhost:8001/docs")

try:
    dp.wait()
    dr.wait()
except KeyboardInterrupt:
    print("\n🛑 Shutting down services...")
    dp.terminate()
    dr.terminate()
