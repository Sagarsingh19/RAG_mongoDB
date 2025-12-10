# Activate venv and run Streamlit app (PowerShell)
if (Test-Path ".venv\Scripts\Activate.ps1") {
    . ".venv\Scripts\Activate.ps1"
} else {
    Write-Host "No virtualenv found. Create one with: python -m venv .venv"
}

python -m streamlit run app.py
