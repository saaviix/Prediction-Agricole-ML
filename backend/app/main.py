from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.models.OrangePredictor import OrangePredictor   # ← modifié

app = FastAPI()
predictor = OrangePredictor()
predictor.load()

class PredictInput(BaseModel):
    spring_temp: float
    spring_rain: float
    spring_hum: float
    summer_temp_max: float
    summer_heat_days: int
    ndvi_mean: float

@app.post("/predict")
def predict(data: PredictInput):
    try:
        pred = predictor.predict(data.dict())
        return {"production_estimee_t_ha": round(pred, 1)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def root():
    return {"message": "API OrangeClim OK"}