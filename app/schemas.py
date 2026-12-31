from pydantic import BaseModel, Field


class Weather(BaseModel):
    temperature: float = Field(ge=-20, le=60)
    rh: float = Field(ge=0, le=100)
    ws: float = Field(ge=0, le=150)
    rain: float = Field(ge=0, le=500)
    


class Prediction(BaseModel):
    fire: bool
    probability: float = Field(ge=0, le=1)
    threshold: float = Field(ge=0, le=1)
