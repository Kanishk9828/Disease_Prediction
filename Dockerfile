FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend .
RUN REACT_APP_SAME_ORIGIN=1 npm run build

FROM python:3.12-slim
WORKDIR /app
COPY deploy/requirements.txt deploy/requirements.txt
RUN pip install --no-cache-dir -r deploy/requirements.txt
COPY deploy deploy
COPY chatbot-service chatbot-service
COPY drug-interaction-service drug-interaction-service
COPY disease-prediction-service/data/symptom_Description.csv disease-prediction-service/data/symptom_precaution.csv disease-prediction-service/data/
COPY drug-recommendation-service/data/drug_recommendations_formatted.csv drug-recommendation-service/data/
COPY --from=web /web/build frontend/build
CMD ["sh", "-c", "uvicorn deploy.server:app --host 0.0.0.0 --port ${PORT:-8000}"]
