# AI-Powered DevSecOps Platform

Academic demonstration project for automated Python code quality checks, basic security pattern scanning, risk estimation and a deployment gate.

## Features
- User registration and login with hashed passwords.
- Upload and analyse Python (`.py`) files.
- Basic syntax and code-quality checks.
- Built-in pattern-based security scanner.
- Explainable baseline failure-risk estimate.
- Combined risk score and demo approve/block decision.
- SQLite analysis history.
- Jenkinsfile and Dockerfile starter configurations.

## Requirements
- Python 3.10+
- VS Code (recommended)

## Run on Windows PowerShell

```powershell
cd AI_DevSecOps_Platform
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser. Register an account and upload `sample_code.py`.

If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Important scope and limitations
- The security scanner is a small demonstration pattern scanner, not a complete vulnerability assessment. It can produce false positives and false negatives.
- Failure prediction is an explainable heuristic baseline, not a trained or validated machine-learning model. Replace it with a model trained on representative, labelled project or operational history before making real deployment decisions.
- The deployment gate records APPROVED/BLOCKED in the app. It does not deploy to a production server.
- The Jenkinsfile is a starter pipeline and assumes a Jenkins agent with Python and shell access.
- Do not upload confidential or third-party code without permission. Use this project only in a trusted local development environment. Set a strong `SECRET_KEY` before any non-demo use.

## Suggested final-review demonstration
1. Register and log in.
2. Upload `sample_code.py`.
3. Explain code quality findings.
4. Explain security pattern findings.
5. Explain the estimated failure probability and overall risk score.
6. Show the approve/block decision and analysis history.
7. Explain how Jenkins and Docker can extend the prototype.

## Project structure
- `app.py`: Flask routes and workflow
- `models/database.py`: SQLite models
- `modules/`: code quality, security, prediction and risk modules
- `templates/`: web pages
- `static/css/`: styles
- `sample_code.py`: sample test input
- `Jenkinsfile`, `Dockerfile`: DevOps starter files
