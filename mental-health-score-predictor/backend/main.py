from pathlib import Path

import joblib
from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import pandas as pd
from pydantic import BaseModel, Field
from typing import Literal
from fastapi.middleware.cors import CORSMiddleware

backend_dir = Path(__file__).resolve().parent
frontend_dir = backend_dir.parent / "frontend"
model = joblib.load(backend_dir / "Mental_Health_Model.pkl")

app= FastAPI()

@app.get("/static/index.html", include_in_schema=False)
def previous_index():
    return RedirectResponse("/")


app.mount("/static", StaticFiles(directory=frontend_dir / "static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class StudentData(BaseModel):
    Age: int = Field(..., ge=10,le=100)
    Gender: str = Literal["Male","Female"]
    Country: str 
    Academic_Level: str = Literal["Undergraduate", "Graduate", "High School"]
    Most_Used_Platform: str = Literal['Facebook', 'LinkedIn', 'Instagram', 'Snapchat', 'Twitter','YouTube', 'TikTok', 'LINE', 'KakaoTalk', 'VKontakte', 'WhatsApp','WeChat']
    Purpose_Of_Use: str = Literal['Networking', 'Education', 'Entertainment', 'News']
    Avg_Daily_Usage_Hours: float= Field(..., ge=0, le=24)
    Daily_Unlocks: int =Field(...,ge=0)
    Study_Hours: float= Field(..., ge=0, le=24)
    Physical_Activity_Hours: float = Field(..., ge=0, le=4)
    Sleep_Hours_Per_Night: float = Field(..., ge=0, le=24)
    Stress_Level: str = Literal['Medium', 'Low', 'Very High', 'High']
    
top_country=['Other', 'India','USA','Canada','Australia','UK','Germany','Mexico','Turkey','France']

class PredictionResponse(BaseModel):
    predicted_mental_health_score: float





@app.get("/")
def greet(request: Request, response: Response):
    response.headers["Vary"] = "Accept"
    if "text/html" in request.headers.get("accept", ""):
        return FileResponse(frontend_dir / "index.html", headers={"Vary": "Accept"})
    return {"message":"Welcome"}

@app.post("/predict", response_model=PredictionResponse)
def predict(data: StudentData):
    country_group= data.Country if data.Country in top_country else "Other"
    input_row = pd.DataFrame([{
        'Age': data.Age,
        'Gender':data.Gender,
        'Country': data.Country,
        'Academic_Level': data.Academic_Level,
        'Most_Used_Platform': data.Most_Used_Platform,
        'Purpose_Of_Use': data.Purpose_Of_Use,
        'Avg_Daily_Usage_Hours': data.Avg_Daily_Usage_Hours,
        'Daily_Unlocks': data.Daily_Unlocks,
        'Study_Hours': data.Study_Hours,
        'Physical_Activity_Hours': data.Physical_Activity_Hours,
        'Sleep_Hours_Per_Night': data.Sleep_Hours_Per_Night,
        'Stress_Level': data.Stress_Level,
        'Grouped_country': country_group
    }])

    prediction= model.predict(input_row)[0]
    return PredictionResponse(predicted_mental_health_score=round(float(prediction),2))



