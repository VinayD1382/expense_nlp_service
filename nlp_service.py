from fastapi import FastAPI
from pydantic import BaseModel
import joblib

app = FastAPI(title="Smart Expense NLP Service")

model = joblib.load("expense_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

class ExpenseData(BaseModel):
    merchant: str
    description: str = ""
    amount: float = 0.0

@app.post("/categorize")
def categorize(data: ExpenseData):
    text = f"{data.merchant} {data.description}"

    X = vectorizer.transform([text])

    category = model.predict(X)[0]

    confidence = float(max(model.predict_proba(X)[0]))

    return {
        "category": category,
        "confidence": round(confidence, 2)
    }
