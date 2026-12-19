# Breast Insights — FP DMV Group 3

Dashboard for the Data Mining and Visualization final project, Department of Statistics, Institut Teknologi Sepuluh Nopember (ITS).

This package ports the latest Group 3 web dashboard to Streamlit without redesigning or simplifying its original frontend. It uses the Streamlit HTML iframe API and includes the complete original interface, CSS, JavaScript, calibrated model parameters, public benchmark data and study figures. The application does not depend on the previously hosted ChatGPT Site.

## 1. Deploy to Streamlit Community Cloud

1. Extract this ZIP on your computer.
2. Create a new repository on GitHub, for example `breast-insights-group3`.
3. Upload the **contents** of this folder (from inside the extracted folder), including `app.py`, `dashboard_bundle.py`, `requirements.txt`, and the entire `dashboard/` directory. Do not upload the ZIP itself as the only repository file. Commit the files.
4. Open [share.streamlit.io](https://share.streamlit.io/) and sign in.
5. Choose **Create app**, then **Yup, I have an app**.
6. Select your GitHub repository, branch (usually `main`), and **Main file path: `app.py`**. You may choose Python 3.12 in Advanced settings.
7. Select **Deploy**. Wait for dependencies to install and the app to start.

The optional `.streamlit/config.toml` file configures the theme. If using the GitHub web uploader and the hidden folder is not included, the app still works.

Official guides: [Deploy your app](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) and [App dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies).

## 2. Run Locally

Install Python (3.12 recommended), open a terminal in the extracted folder, and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## 3. Repository Structure

```
app.py                     # Streamlit entrypoint
dashboard_bundle.py         # Embeds trusted local dashboard files
requirements.txt            # Python dependency
.streamlit/config.toml      # Optional Streamlit theme
dashboard/
  index.html                # Three user workspaces (Group 3)
  portal.css                # Visual design and responsive layout
  portal.js                 # Clinical inference and education
  research-upload.js        # Connected clinical/research data processing
  research.html             # Original statistical research dashboard
  model.json                # Reconstructed calibrated model and reference examples
  wdbc_benchmark.csv        # Public, de-identified WDBC benchmark
  clinical_template.csv     # Blank CSV template
  assets/                   # Original notebook figures
tests/
  verify_bundle.py          # Offline smoke checks for the HTML packaging
```

## 4. Features & Data Workflow

- **Clinical Decision Support:** enter five FNA measurements manually or upload a CSV with one or multiple de-identified demonstration cases. The fixed research model evaluates them locally in your browser. Individual model demonstrations, zone assignments, feature contributions, and percentile profiles are available. Optional reference labels are used for evaluation only.
- **Breast Health Education:** interactive learning cards, a knowledge quiz, myth-or-fact activity, and a non-diagnostic awareness questionnaire.
- **Research Lab:** original benchmark results and figures, together with descriptive statistics and evaluation of the same clinical dataset session. Accuracy and ROC-AUC require actual reference diagnoses; unlabeled cases are not treated as ground truth.

The model uses the same five selected WDBC features and the original calibrated logistic-regression procedure reconstructed from the publicly available dataset. Reconstruction was checked against the notebook's hold-out metrics and thresholds. Uploads do not retrain or recalibrate the fixed model.

### CSV columns

Use the names from `dashboard/clinical_template.csv`:

```text
texture_worst,symmetry_worst,smoothness_worst,concave points_mean,radius_worst
```

An optional `diagnosis` column accepts B/M (or Benign/Malignant); if you use 0/1, select the explicit mapping in the clinical interface. Use the benchmark example within the dashboard to test the workflow.

All uploaded CSV data remains in browser memory. Do not submit names, identifiers, or actual clinical patient data. Closing or refreshing the page clears the session. Download reports if you need to retain de-identified demonstration results.

## 5. Important Limitations

This academic prototype is not a clinical diagnostic system, does not predict cancer from self-reported symptoms, and has not been externally validated. The calibrated model estimates benchmark-class membership from digitized nuclear measurements; it cannot replace professional assessment or guide treatment. The WDBC benchmark example includes both training and test records; its full-dataset descriptive metrics are not independent hold-out validation.

The Streamlit port embeds the dashboard using `st.iframe`, so the model and educational interactions deliberately remain in JavaScript instead of sending user-uploaded information to the Python server. The original study opens inside an in-app overlay; closing it returns to the same clinical/research session. Some original raster chart labels may still reflect the notebook's original language.

## 6. Offline Verification

Run `python tests/verify_bundle.py` to verify that the source, model, local chart assets and CSV references are included and that the generated browser HTML is self-contained. Node.js is optional for an additional JavaScript numerical test (`node tests/verify_model.js`).

## 7. Credits

Safira Aulia Rohma · Jevika Dinda Olivia · Fritty Hutasoit  
Group 3 — Data Mining and Visualization  
Department of Statistics, Institut Teknologi Sepuluh Nopember (ITS)

Public dataset: Wisconsin Diagnostic Breast Cancer (WDBC), distributed through scikit-learn and originally from the UCI Machine Learning Repository.
