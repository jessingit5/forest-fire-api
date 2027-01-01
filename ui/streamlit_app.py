import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Forest Fire Predictor", page_icon="🔥")
st.title("Forest Fire Predictor")
st.write("Set today's weather and see if it looks like a fire day.")

with st.form("weather"):
    temperature = st.slider("Temperature (C)", 0, 50, 30)
    rh = st.slider("Humidity (%)", 0, 100, 55)
    ws = st.slider("Wind speed (km/h)", 0, 60, 15)
    rain = st.number_input("Rain (mm)", 0.0, 100.0, 0.0, step=0.1)
    submitted = st.form_submit_button("Predict")

if submitted:
    weather = {"temperature": temperature, "rh": rh, "ws": ws, "rain": rain}
    try:
        response = requests.post(f"{API_URL}/predict", json=weather, timeout=5)
        response.raise_for_status()
    except requests.RequestException as error:
        st.error(f"Could not get a prediction from the API: {error}")
        st.stop()

    result = response.json()
    if result["fire"]:
        st.error("Fire day")
    else:
        st.success("No fire expected")

    st.metric("Fire probability", f"{result['probability']:.0%}")
    st.progress(result["probability"])
    st.caption(f"Says fire at {result['threshold']:.0%} or higher.")

st.caption("Learning project, not a safety tool. In testing it missed 8 of 23 fires, mostly on cooler, dry days.")