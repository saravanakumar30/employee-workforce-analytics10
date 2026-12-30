# Employee Attendance, Leave and Workforce Utilization Analytics

A complete Python + Streamlit analytics project built around the supplied synthetic HR dataset.

## Dataset
- 500 employees
- 2 years: 1 January 2024 to 31 December 2025
- 255,500 attendance records
- 5,000 leave requests
- 17,896 overtime records
- 10 departments

All employee and payroll-related records are synthetic and fictional.

## Features
1. Executive workforce dashboard
2. Attendance analysis
3. Leave analysis
4. Absenteeism analysis
5. Overtime hours and cost analysis
6. Workforce utilization analysis
7. Data explorer and CSV export

## Run in VS Code (Windows PowerShell)

1. Extract the project ZIP.
2. Open the `Employee_Workforce_Analytics_Project` folder in VS Code.
3. Open the VS Code terminal.
4. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

5. Activate it. If PowerShell blocks activation, use the command prompt alternative below.

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If execution policy blocks the command, either run this for the current terminal session:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

   Or use Command Prompt:

   ```cmd
   .venv\Scripts\activate.bat
   ```

6. Install packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

7. Set your MySQL password in the `.env` file, and make sure MySQL is running.

8. Create and load the database (first time only):

   ```powershell
   python setup_database.py
   python test_connection.py
   ```

9. Start FastAPI in the first terminal:

   ```powershell
   python -m uvicorn main:app --reload
   ```

   Check the MySQL connection at `http://127.0.0.1:8000/health`.

10. Start Streamlit in a second terminal (activate `.venv` there too):

    ```powershell
    python -m streamlit run app.py
    ```

## How it connects

Streamlit (`app.py`) → HTTP → FastAPI (`main.py`) → `db_data.py` / `db.py` → MySQL

## KPI definitions used
- Attendance participation rate = (Present + Work From Home + Half Day records) / scheduled attendance records × 100.
- Absenteeism rate = Absent records / scheduled attendance records × 100.
- Approved leave days = sum of Total_Leave_Days where Leave_Status is Approved.
- Overtime cost = sum of Overtime_Cost_INR.
- Workforce utilization = Productive_Hours / Scheduled_Hours × 100.

These are project definitions. In a real organization, HR policies may define attendance, paid leave, half-days and productive hours differently. Check the definitions before making operational decisions.
