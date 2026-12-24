# Disease_Prediction

Pick your symptoms and see which illnesses they resemble. A student project, not medical advice.

Live: https://kanishk-disease-prediction.vercel.app

## Run it

```bash
export DATABASE_URL=postgresql://user:password@localhost:5432/health
pip install -r requirements.txt
uvicorn deploy.server:app --port 8000

cd frontend && npm install && npm start   # http://localhost:3000, sends /api to port 8000
```

`deploy/server.py` serves every feature from one process. The `*-service` folders are the original six services; the frontend now talks to the single server.

Medicine checks quote the FDA drug labels from [openFDA](https://open.fda.gov). Explanations come from Wikipedia and RxNorm.
