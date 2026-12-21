"""Heart Disease Risk Predictor - Streamlit frontend for the KNN model."""
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

MODEL_DIR = Path(__file__).parent / "model"

st.set_page_config(page_title="Heart Disease Predictor", page_icon="❤️", layout="centered")


@st.cache_resource
def load_artifacts():
    model = joblib.load(MODEL_DIR / "KNN_heart.pkl")
    scaler = joblib.load(MODEL_DIR / "scaler.pkl")
    columns = joblib.load(MODEL_DIR / "columns.pkl")
    return model, scaler, columns


def build_features(inputs: dict, columns: list) -> pd.DataFrame:
    """Turn raw form inputs into the one-hot encoded row the model was trained on."""
    row = {c: 0 for c in columns}
    row["Age"] = inputs["age"]
    row["RestingBP"] = inputs["resting_bp"]
    row["Cholesterol"] = inputs["cholesterol"]
    row["FastingBS"] = 1 if inputs["fasting_bs"] else 0
    row["MaxHR"] = inputs["max_hr"]
    row["Oldpeak"] = inputs["oldpeak"]

    # One-hot columns (drop_first encoding: the baseline category is all zeros)
    row["Sex_M"] = 1 if inputs["sex"] == "Male" else 0
    row["ExerciseAngina_Y"] = 1 if inputs["exercise_angina"] == "Yes" else 0
    for cp in ("ATA", "NAP", "TA"):          # baseline: ASY
        row[f"ChestPainType_{cp}"] = 1 if inputs["chest_pain"] == cp else 0
    for ecg in ("Normal", "ST"):             # baseline: LVH
        row[f"RestingECG_{ecg}"] = 1 if inputs["resting_ecg"] == ecg else 0
    for sl in ("Flat", "Up"):                # baseline: Down
        row[f"ST_Slope_{sl}"] = 1 if inputs["st_slope"] == sl else 0

    return pd.DataFrame([row], columns=columns)


try:
    model, scaler, columns = load_artifacts()
except Exception as e:  # missing files / version mismatch
    st.error(f"Could not load model files from `{MODEL_DIR}`: {e}")
    st.stop()

st.title("❤️ Heart Disease Risk Predictor")
st.caption("A K-Nearest Neighbours model trained on clinical measurements. "
           "For educational use only. This is not a medical diagnosis.")

with st.form("patient_form"):
    c1, c2 = st.columns(2)
    with c1:
        age = st.number_input("Age", 1, 120, 50)
        sex = st.selectbox("Sex", ["Male", "Female"])
        chest_pain = st.selectbox(
            "Chest pain type",
            ["ASY", "ATA", "NAP", "TA"],
            format_func=lambda x: {
                "ASY": "ASY – Asymptomatic",
                "ATA": "ATA – Atypical angina",
                "NAP": "NAP – Non-anginal pain",
                "TA": "TA – Typical angina",
            }[x],
        )
        resting_bp = st.number_input("Resting blood pressure (mm Hg)", 50, 250, 120)
        cholesterol = st.number_input("Cholesterol (mg/dL)", 50, 700, 200)
        fasting_bs = st.checkbox("Fasting blood sugar > 120 mg/dL")
    with c2:
        resting_ecg = st.selectbox(
            "Resting ECG",
            ["Normal", "ST", "LVH"],
            format_func=lambda x: {
                "Normal": "Normal",
                "ST": "ST – ST-T wave abnormality",
                "LVH": "LVH – Left ventricular hypertrophy",
            }[x],
        )
        max_hr = st.number_input("Max heart rate achieved", 40, 250, 150)
        exercise_angina = st.selectbox("Exercise-induced angina", ["No", "Yes"])
        oldpeak = st.number_input("Oldpeak (ST depression)", -3.0, 8.0, 0.0, step=0.1)
        st_slope = st.selectbox(
            "ST slope", ["Up", "Flat", "Down"],
        )
    submitted = st.form_submit_button("Predict", use_container_width=True)

if submitted:
    X = build_features(
        dict(age=age, sex=sex, chest_pain=chest_pain, resting_bp=resting_bp,
             cholesterol=cholesterol, fasting_bs=fasting_bs, resting_ecg=resting_ecg,
             max_hr=max_hr, exercise_angina=exercise_angina, oldpeak=oldpeak,
             st_slope=st_slope),
        columns,
    )
    X_scaled = scaler.transform(X)
    pred = int(model.predict(X_scaled)[0])
    proba = float(model.predict_proba(X_scaled)[0][1])

    st.divider()
    if pred == 1:
        st.error("⚠️ **Higher risk of heart disease indicated.**")
    else:
        st.success("✅ **Lower risk of heart disease indicated.**")
    st.metric("Model estimated probability of heart disease", f"{proba:.0%}")
    st.progress(proba)
    st.caption("Please consult a qualified doctor for any real health concern.")

    with st.expander("Show processed model input"):
        st.dataframe(X.T.rename(columns={0: "value"}))

# ---------- Footer ----------
st.divider()
st.markdown(
    "<p style='text-align:center; color:gray;'>"
    "Made with ❤️ by <b>Shadan Ghazi</b> · "
    "<a href='https://github.com/shadanghazi' target='_blank'>GitHub</a>"
    "</p>",
    unsafe_allow_html=True,
)
