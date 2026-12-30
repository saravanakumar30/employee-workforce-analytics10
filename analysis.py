import numpy as np
import pandas as pd


def prepare_data(raw):
    employees = raw["employees"].copy()
    attendance = raw["attendance"].copy()
    leave = raw["leave"].copy()
    overtime = raw["overtime"].copy()
    departments = raw["departments"].copy()

    # Department details always come from the departments table.
    employees = employees.drop(
        columns=["Department_Name", "Manager_Name", "Location"], errors="ignore"
    )
    employees["Gender"] = employees["Gender"].replace({"male": "Male", "female": "Female"})
    employees = employees.merge(
        departments[["Department_ID", "Department_Name", "Manager_Name", "Location"]],
        on="Department_ID",
        how="left",
        validate="many_to_one"
    )

    attendance["Attendance_Date"] = pd.to_datetime(attendance["Attendance_Date"], errors="coerce")
    attendance["Working_Hours"] = pd.to_numeric(attendance["Working_Hours"], errors="coerce").fillna(0)
    attendance["Productive_Hours"] = pd.to_numeric(attendance["Productive_Hours"], errors="coerce").fillna(0)
    attendance["Scheduled_Hours"] = pd.to_numeric(attendance["Scheduled_Hours"], errors="coerce").fillna(0)
    attendance["Late_Minutes"] = pd.to_numeric(attendance["Late_Minutes"], errors="coerce").fillna(0)

    leave["Start_Date"] = pd.to_datetime(leave["Start_Date"], errors="coerce")
    leave["End_Date"] = pd.to_datetime(leave["End_Date"], errors="coerce")
    leave["Total_Leave_Days"] = pd.to_numeric(leave["Total_Leave_Days"], errors="coerce").fillna(0)

    overtime["Attendance_Date"] = pd.to_datetime(overtime["Attendance_Date"], errors="coerce")
    overtime["Overtime_Hours"] = pd.to_numeric(overtime["Overtime_Hours"], errors="coerce").fillna(0)
    overtime["Overtime_Cost_INR"] = pd.to_numeric(overtime["Overtime_Cost_INR"], errors="coerce").fillna(0)

    attendance = attendance.merge(
        employees[["Employee_ID", "Employee_Name", "Department_ID"]],
        on="Employee_ID", how="left"
    )
    attendance = attendance.merge(departments, on="Department_ID", how="left")

    overtime = overtime.merge(
        employees[["Employee_ID", "Employee_Name", "Department_ID"]],
        on="Employee_ID", how="left"
    )
    overtime = overtime.merge(departments, on="Department_ID", how="left")

    return {
        "employees": employees,
        "attendance": attendance,
        "leave": leave,
        "overtime": overtime,
        "departments": departments,
    }


def calculate_kpis(attendance, leave, overtime, employees):
    total = len(attendance)
    present = attendance["Attendance_Status"].isin(
        ["Present", "Work From Home", "Half Day"]
    ).sum()
    absent = (attendance["Attendance_Status"] == "Absent").sum()
    approved = leave[leave["Leave_Status"] == "Approved"] if not leave.empty else leave
    return {
        "employees": employees["Employee_ID"].nunique(),
        "attendance_rate": present / total * 100 if total else 0,
        "absenteeism_rate": absent / total * 100 if total else 0,
        "approved_leave_days": approved["Total_Leave_Days"].sum() if not approved.empty else 0,
        "overtime_hours": overtime["Overtime_Hours"].sum() if not overtime.empty else 0,
    }


def monthly_attendance(attendance):
    if attendance.empty:
        return pd.DataFrame()
    df = attendance.copy()
    df["Month"] = df["Attendance_Date"].dt.to_period("M").astype(str)
    grouped = df.groupby("Month").agg(
        Scheduled_Records=("Attendance_ID", "count"),
        Present_Records=("Attendance_Status", lambda s: s.isin(["Present", "Work From Home", "Half Day"]).sum()),
        Absent_Records=("Attendance_Status", lambda s: (s == "Absent").sum()),
    ).reset_index()
    grouped["Attendance_Rate"] = grouped["Present_Records"] / grouped["Scheduled_Records"] * 100
    grouped["Absenteeism_Rate"] = grouped["Absent_Records"] / grouped["Scheduled_Records"] * 100
    return grouped


def overtime_summary(overtime):
    return {
        "records": len(overtime),
        "hours": overtime["Overtime_Hours"].sum() if not overtime.empty else 0,
        "cost": overtime["Overtime_Cost_INR"].sum() if not overtime.empty else 0,
    }


def utilization_summary(attendance):
    if attendance.empty:
        return pd.DataFrame()
    df = attendance.groupby(
        ["Employee_ID", "Employee_Name", "Department_Name"], as_index=False
    ).agg(
        Scheduled_Hours=("Scheduled_Hours", "sum"),
        Productive_Hours=("Productive_Hours", "sum"),
        Working_Hours=("Working_Hours", "sum"),
    )
    df["Utilization_Rate"] = np.where(
        df["Scheduled_Hours"] > 0,
        df["Productive_Hours"] / df["Scheduled_Hours"] * 100,
        0,
    ).round(2)
    return df
