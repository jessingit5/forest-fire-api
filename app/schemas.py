"""Milestone 4: request and response shapes."""
from pydantic import BaseModel


class Weather(BaseModel):
    # TODO: temperature (C, -20 to 60), rh (%, 0 to 100),
    #       ws (km/h, 0 to 150), rain (mm, 0 to 500)
    # Use Field(ge=..., le=...) so bad input gets a 422.
    pass


class Prediction(BaseModel):
    # TODO: fire (bool), probability (float), threshold (float)
    pass
