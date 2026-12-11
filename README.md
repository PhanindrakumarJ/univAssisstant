1. CLI to Install Dependencies:

   python -m pip install -r requirements.txt

2. CLI to Activate Virtual Environment:

   .\backend\venv\Scripts\Activate.ps1

3. CLI to Generate Requirements:

   python -m pip freeze > requirements.txt

4. CLI to Run Backend:

   uvicorn backend.main:app --reload

5. CLI to List Installed Packages:

   python -m pip list

6. CLI to Deactivate Virtual Environment:

   deactivate