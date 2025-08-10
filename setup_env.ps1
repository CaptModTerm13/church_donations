# PowerShell script to set up virtual environment and install dependencies
param(
    [string]$PythonExe = 'python'
)

Write-Host 'Creating virtual environment (.venv)...'
& $PythonExe -m venv .venv

Write-Host 'Activating virtual environment...'
. .\.venv\Scripts\Activate.ps1

Write-Host 'Upgrading pip...'
python -m pip install --upgrade pip

Write-Host 'Installing requirements...'
pip install -r requirements.txt

Write-Host 'Setup complete.'
