# Nirnay Streamlit Demo

This folder contains a standalone Streamlit demo app for the Nirnay hackathon presentation.

It is intentionally simple, deterministic, and deployment-friendly for Streamlit Community Cloud.

## Included screens

1. Command Dashboard
2. Document Intake
3. Protected View
4. SAE Review
5. Version Compare
6. Audit Trail

## Local run

From this folder:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment to Streamlit Community Cloud

1. Push the repository to GitHub.
2. In Streamlit Community Cloud, create a new app from the repo.
3. Set the app file path to:

```text
streamlit_demo/app.py
```

4. If needed, set the working directory to the repository root.
5. Ensure the dependency file is:

```text
streamlit_demo/requirements.txt
```

6. Deploy.

## Demo notes

- Uses seeded synthetic case data only
- No live OCR, LLM, or API integrations
- One active case persists across screens using `st.session_state`
- Reviewer confirmation and audit logging are explicit throughout the flow
