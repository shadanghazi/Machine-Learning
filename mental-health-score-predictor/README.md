# 🧠 Mental Health Score Predictor

**[Open the live app](https://mental-health-predictor-by-shadanghazi.onrender.com/)**

**Mindwell** is a web app developed by [Shadan Ghazi](https://github.com/shadanghazi). It uses a random forest to estimate a student's mental health score from 12 answers about their background, social media use, daily routine, and stress.

The score is an educational estimate. It cannot diagnose a mental health condition or establish what causes changes in wellbeing.

## Run locally

From the `mental-health-score-predictor` folder, use Python 3.13 and scikit-learn 1.6.1, the version used to save the model. The app loads the saved model directly, so you can skip training.

```powershell
python -m pip install -r backend/requirements.txt scikit-learn==1.6.1
python -m uvicorn backend.main:app --reload
```

Open [Mindwell](http://127.0.0.1:8000/), complete the three steps, and select **Get my score**. Use **Edit answers** to try another scenario or **Start over** to clear the form.

FastAPI serves both the page and the prediction endpoint. To try `POST /predict` directly, open the [interactive API docs](http://127.0.0.1:8000/docs).

For a separate frontend preview, keep FastAPI running on port 8000 and open [frontend/index.html](./frontend/index.html) with VS Code Live Server on port 5500.

## Dataset and inputs

The [student dataset](./backend/Student%20Social%20Media%20And%20Mental%20Health%20Impact.csv) contains 5,000 rows. The prediction target is `Mental_Health_Score`.

| Step | Inputs |
|---|---|
| Profile | Age, gender, country, academic level |
| Social media | Most used platform, purpose of use, daily usage hours, daily phone unlocks |
| Lifestyle | Study hours, physical activity hours, nightly sleep hours, stress level |

The dataset covers ages 18–24 and records gender as male or female. The API accepts ages 10–100, but estimates outside the observed age range may be less reliable. Observed scores ranged from 3.6 to 9.4.

## Model results

The [training notebook](./backend/Untitled1.ipynb) reports the following results on a 30% test split with `random_state=42`. Higher R² and lower errors indicate a better fit on this split.

| Model | Test R² | Mean absolute error | Root mean squared error |
|---|---:|---:|---:|
| Linear regression | 0.740 | 0.536 | 0.676 |
| **Random forest (used by the app)** | **0.878** | **0.347** | **0.464** |
| Tuned random forest | 0.840 | 0.409 | 0.530 |

The [FastAPI backend](./backend/main.py) loads the [saved pipeline](./backend/Mental_Health_Model.pkl) with joblib. It applies the same preprocessing used during training and returns the estimate rounded to two decimal places. The [frontend](./frontend/) uses HTML, CSS, and JavaScript.
