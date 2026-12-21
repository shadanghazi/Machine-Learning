# ❤️ Heart Disease Prediction

A machine learning project that predicts whether a patient is likely to have heart disease from basic clinical measurements. Five classification algorithms were trained and compared, and the **K-Nearest Neighbours (KNN)** model was deployed behind an interactive **Streamlit** web app.

> ⚠️ **Disclaimer:** This project is for learning and demonstration only. It is not a medical device and must not be used for real diagnosis or treatment decisions.

**🔗 Live demo:** [heart-disease-prediction-sg.streamlit.app](https://heart-disease-prediction-sg.streamlit.app)

---

## 📌 Project Overview

| | |
|---|---|
| **Problem** | Binary classification: heart disease (1) or no heart disease (0) |
| **Dataset** | Heart Failure Prediction dataset (918 patients, 11 features) |
| **Models compared** | Logistic Regression, KNN, Naive Bayes, Decision Tree, SVM |
| **Deployed model** | KNN |
| **Frontend** | Streamlit |
| **Language** | Python |

## 📊 Dataset

The data (`heart.csv`) contains one row per patient with these features:

| Feature | Description |
|---|---|
| `Age` | Age in years |
| `Sex` | M / F |
| `ChestPainType` | TA (typical angina), ATA (atypical angina), NAP (non-anginal pain), ASY (asymptomatic) |
| `RestingBP` | Resting blood pressure (mm Hg) |
| `Cholesterol` | Serum cholesterol (mg/dL) |
| `FastingBS` | Fasting blood sugar > 120 mg/dL (1 = yes, 0 = no) |
| `RestingECG` | Normal, ST (ST-T wave abnormality), LVH (left ventricular hypertrophy) |
| `MaxHR` | Maximum heart rate achieved |
| `ExerciseAngina` | Exercise-induced angina (Y / N) |
| `Oldpeak` | ST depression induced by exercise |
| `ST_Slope` | Slope of the peak exercise ST segment: Up, Flat, Down |
| `HeartDisease` | **Target**: 1 = heart disease, 0 = normal |

## 🔬 Workflow

1. **Exploratory data analysis**: shape, data types, summary statistics, duplicates, missing values, target balance, feature distributions, count plots against the target, a cholesterol box plot and a correlation heatmap.
2. **Data cleaning**: `Cholesterol` and `RestingBP` contained physiologically impossible `0` values. These were replaced with the mean of the non-zero values.
3. **Encoding**: categorical columns were one-hot encoded with `pd.get_dummies(drop_first=True)`, giving 15 input features.
4. **Train/test split**: 80/20, stratified on the target, `random_state=42`.
5. **Scaling**: `StandardScaler` fitted on the training set only (to avoid data leakage) and applied to the test set.
6. **Model training and comparison**: five classifiers evaluated on accuracy and F1-score.
7. **Deployment**: the KNN model, scaler and column list were saved with `joblib` and wrapped in a Streamlit app.

## 🏆 Results

All models were trained on the same 80% training split and evaluated on the 20% held-out test set.

| Model | Accuracy | F1-Score |
|---|---|---|
| Logistic Regression | 0.8750 | 0.8878 |
| **KNN** ✅ | **0.8859** | **0.8986** |
| Naive Bayes | 0.8696 | 0.8788 |
| Decision Tree | 0.7500 | 0.7629 |
| SVM | 0.8641 | 0.8804 |

## 📁 Repository Structure

```
heart-disease-prediction/
├── app.py                  # Streamlit web app
├── requirements.txt        # Python dependencies
├── heart.csv               # Dataset
├── heartdisease.ipynb      # EDA, preprocessing and model training
├── model/
│   ├── KNN_heart.pkl       # Trained KNN model
│   ├── scaler.pkl          # Fitted StandardScaler
│   └── columns.pkl         # Feature column order used in training
└── README.md
```

## 🚀 Run Locally

```bash
git clone https://github.com/shadanghazi/Machine-Learning.git
cd Machine-Learning/heart-disease-prediction

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`.

> The saved model was created with **scikit-learn 1.6.1**, so `requirements.txt` pins that version. Using a different version may produce warnings or errors when loading the `.pkl` files.

## 🖥️ How the App Works

1. The user enters patient details in the form (age, blood pressure, chest pain type, etc.).
2. The inputs are converted into the same 15 one-hot encoded columns used in training.
3. The saved scaler standardises the values.
4. The KNN model predicts the class and the probability of heart disease, which is shown on screen.

## ☁️ Deployment

Deployed on **Streamlit Community Cloud**: push this repo to GitHub, sign in at [share.streamlit.io](https://share.streamlit.io), select the repo and set the main file path to `heart-disease-prediction/app.py`.

## 🛠️ Tech Stack

Python · Pandas · NumPy · Matplotlib · Seaborn · scikit-learn · Joblib · Streamlit

## 🔮 Possible Improvements

- Hyperparameter tuning (e.g. `GridSearchCV` for the value of `k` in KNN)
- Cross-validation instead of a single train/test split
- Try ensemble models such as Random Forest or Gradient Boosting
- Evaluate with precision, recall and ROC-AUC, which matter in medical settings
- Add model explainability (e.g. SHAP)

## 👤 Author

**Shadan Ghazi**

GitHub: [@shadanghazi](https://github.com/shadanghazi)

---

⭐ If you found this project useful, consider giving it a star!
