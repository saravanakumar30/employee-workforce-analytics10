"""Create the MySQL database and load the CSV files. Safe to run again:
tables that already contain rows are left unchanged."""
import os
from pathlib import Path

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")
DB_NAME = os.getenv("DB_NAME", "workforce_analytics")

# Table order matters only for readability. Each entry: column definitions.
TABLES = {
    "departments": """Department_ID VARCHAR(20) PRIMARY KEY,
        Department_Name VARCHAR(100), Manager_Name VARCHAR(100), Location VARCHAR(100)""",
    "employees": """Employee_ID VARCHAR(20) PRIMARY KEY,
        Employee_Name VARCHAR(100) NOT NULL, Gender VARCHAR(30), Age INT,
        Department_ID VARCHAR(20), Designation VARCHAR(100), Joining_Date DATE,
        Salary_INR DECIMAL(12,2), Employment_Status VARCHAR(30)""",
    "attendance": """Attendance_ID VARCHAR(20) PRIMARY KEY, Employee_ID VARCHAR(20),
        Attendance_Date DATE, Check_In VARCHAR(10), Check_Out VARCHAR(10),
        Scheduled_Hours DOUBLE, Working_Hours DOUBLE, Productive_Hours DOUBLE,
        Attendance_Status VARCHAR(30), Late_Minutes INT, INDEX (Employee_ID)""",
    "leave": """Leave_ID VARCHAR(20) PRIMARY KEY, Employee_ID VARCHAR(20),
        Leave_Type VARCHAR(50), Start_Date DATE, End_Date DATE,
        Total_Leave_Days DOUBLE, Leave_Status VARCHAR(30),
        Reason_Category VARCHAR(100), INDEX (Employee_ID)""",
    "overtime": """Overtime_ID VARCHAR(20) PRIMARY KEY, Employee_ID VARCHAR(20),
        Attendance_Date DATE, Regular_Hours DOUBLE, Overtime_Hours DOUBLE,
        Overtime_Cost_INR DOUBLE, Approval_Status VARCHAR(30), INDEX (Employee_ID)""",
}


def main():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
    )
    cursor = connection.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
    cursor.execute(f"USE `{DB_NAME}`")

    for table, definition in TABLES.items():
        cursor.execute(f"CREATE TABLE IF NOT EXISTS `{table}` ({definition})")
        cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
        if cursor.fetchone()[0]:
            print(f"{table}: already has data, skipped")
            continue

        cursor.execute(f"SHOW COLUMNS FROM `{table}`")
        table_columns = [row[0] for row in cursor.fetchall()]
        frame = pd.read_csv(BASE / "data" / f"{table}.csv", encoding="utf-8-sig")
        columns = [column for column in frame.columns if column in table_columns]
        frame = frame[columns].astype(object)
        rows = frame.where(frame.notna(), None).values.tolist()

        query = "INSERT INTO `{}` ({}) VALUES ({})".format(
            table,
            ", ".join(f"`{column}`" for column in columns),
            ", ".join(["%s"] * len(columns)),
        )
        for start in range(0, len(rows), 5000):
            cursor.executemany(query, rows[start:start + 5000])
        connection.commit()
        print(f"{table}: loaded {len(rows):,} rows")

    cursor.close()
    connection.close()


if __name__ == "__main__":
    main()
