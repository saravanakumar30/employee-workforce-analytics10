from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict

from db import get_db_connection
from db_data import (
    fetch_dashboard_data,
    fetch_employees,
    add_new_employee,
    update_employee_db,
    delete_employee_db,
    fetch_delete_history,
)


app = FastAPI(
    title="S&S TECHNOLOGY",
    description="WORKFORCE ANALYTICS API",
    version="1.0.0",
)


class EmployeeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    Employee_ID: str
    Employee_Name: str
    Gender: Optional[str] = None
    Age: Optional[int] = None
    Department_ID: Optional[str] = None
    Designation: Optional[str] = None
    Joining_Date: Optional[date] = None
    Salary_INR: Optional[float] = None
    Employment_Status: Optional[str] = None


class EmployeeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    Employee_Name: Optional[str] = None
    Gender: Optional[str] = None
    Age: Optional[int] = None
    Department_ID: Optional[str] = None
    Designation: Optional[str] = None
    Joining_Date: Optional[date] = None
    Salary_INR: Optional[float] = None
    Employment_Status: Optional[str] = None


@app.get("/")
def root():
    return {"message": "M&P Solutions HR API is running"}


@app.get("/health")
def health():
    """Check that FastAPI can reach MySQL."""
    try:
        get_db_connection().close()
        return {"api": "ok", "mysql": "connected"}
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"MySQL not connected: {error}")


@app.get("/get-employees")
def get_employees():
    """Return employee rows as JSON objects."""
    try:
        return {"data": fetch_employees()}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
        
# @app.get("/get-dashboard-data")
# def get_dashboard_data():
#     """Return all five tables required by the Streamlit analytics dashboard."""
#     try:
#         return fetch_dashboard_data()
#     except Exception as error:
#         raise HTTPException(status_code=500, detail=str(error))



@app.post("/add-employee", status_code=201)
def add_employee(employee: EmployeeCreate):
    try:
        return add_new_employee(employee.model_dump())
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.put("/update-employee/{employee_id}")
def update_employee(employee_id: str, employee: EmployeeUpdate):
    try:
        payload = employee.model_dump(exclude_unset=True)
        return update_employee_db(employee_id, payload)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.delete("/delete-employee/{employee_id}")
def delete_employee_api(employee_id: str):
    try:
        return delete_employee_db(employee_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/employee-delete-history")
def employee_delete_history():
    try:
        return {"data": fetch_delete_history()}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
