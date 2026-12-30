from db import get_db_connection


TABLE_QUERIES = {
    "employees": "SELECT * FROM workforce_analytics.employees",
    "attendance": "SELECT * FROM workforce_analytics.attendance",
    "leave": "SELECT * FROM workforce_analytics.`leave`",
    "overtime": "SELECT * FROM workforce_analytics.overtime",
    "departments": "SELECT * FROM workforce_analytics.departments",
}


def _fetch_rows(cursor, query, params=None):
    cursor.execute(query, params or ())
    return cursor.fetchall()


def fetch_employees():
    """Fetch only employee rows for the lightweight employee endpoint."""
    connection = get_db_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM workforce_analytics.employees")
        return cursor.fetchall()
    finally:
        if cursor:
            cursor.close()
        connection.close()

# def fetch_dashboard_data():
#     """Fetch all tables required by the Streamlit dashboard."""
#     connection = get_db_connection()
#     cursor = None
#     try:
#         cursor = connection.cursor(dictionary=True)
#         return {
#             table: _fetch_rows(cursor, query)
#             for table, query in TABLE_QUERIES.items()
#         }
#     finally:
#         if cursor:
#             cursor.close()
#         connection.close()


def add_new_employee(employee):
    connection = get_db_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        columns = list(employee.keys())
        column_sql = ", ".join(f"`{column}`" for column in columns)
        placeholders = ", ".join(["%s"] * len(columns))
        query = (
            f"INSERT INTO workforce_analytics.employees "
            f"({column_sql}) VALUES ({placeholders})"
        )
        cursor.execute(query, [employee[column] for column in columns])
        connection.commit()
        return {
            "message": f"Employee {employee['Employee_ID']} added successfully",
            "Employee_ID": employee["Employee_ID"],
        }
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        connection.close()


def update_employee_db(employee_id, employee):
    allowed_columns = {
        "Employee_Name", "Gender", "Age", "Department_ID",
        "Designation", "Joining_Date", "Salary_INR", "Employment_Status",
    }
    update_fields = {
        key: value for key, value in employee.items()
        if key in allowed_columns
    }
    if not update_fields:
        raise ValueError("No valid employee fields were supplied for update.")

    connection = get_db_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        set_clause = ", ".join(f"`{column}` = %s" for column in update_fields)
        query = (
            f"UPDATE workforce_analytics.employees SET {set_clause} "
            f"WHERE Employee_ID = %s"
        )
        cursor.execute(
            query,
            list(update_fields.values()) + [employee_id],
        )
        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT Employee_ID FROM workforce_analytics.employees "
                "WHERE Employee_ID = %s",
                (employee_id,),
            )
            if cursor.fetchone() is None:
                raise LookupError(f"Employee {employee_id} was not found.")
        connection.commit()
        return {"message": f"Employee {employee_id} updated successfully"}
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        connection.close()


def _ensure_delete_history_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workforce_analytics.employee_delete_history (
            History_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(100) NOT NULL,
            Employee_Name VARCHAR(255),
            Department_ID VARCHAR(100),
            Department_Name VARCHAR(255),
            Deleted_At TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            Deleted_By VARCHAR(100) NOT NULL DEFAULT 'Admin'
        )
    """)


def delete_employee_db(employee_id):
    """Archive and delete an employee only when no dependent rows exist."""
    connection = get_db_connection()
    cursor = None
    try:
        connection.start_transaction()
        cursor = connection.cursor(dictionary=True)
        _ensure_delete_history_table(cursor)

        cursor.execute(
            """
            SELECT e.Employee_ID, e.Employee_Name, e.Department_ID,
                   d.Department_Name
            FROM workforce_analytics.employees e
            LEFT JOIN workforce_analytics.departments d
              ON d.Department_ID = e.Department_ID
            WHERE e.Employee_ID = %s
            FOR UPDATE
            """,
            (employee_id,),
        )
        employee = cursor.fetchone()
        if employee is None:
            raise LookupError(f"Employee {employee_id} was not found.")

        related_records = {}
        for table in ("attendance", "leave", "overtime"):
            cursor.execute(
                f"SELECT COUNT(*) AS total FROM workforce_analytics.`{table}` "
                "WHERE Employee_ID = %s",
                (employee_id,),
            )
            related_records[table] = cursor.fetchone()["total"]

        if any(related_records.values()):
            raise ValueError(
                "Deletion is blocked because this employee has attendance, "
                f"leave or overtime history. Related records: {related_records}"
            )

        cursor.execute(
            """
            INSERT INTO workforce_analytics.employee_delete_history
                (Employee_ID, Employee_Name, Department_ID, Department_Name, Deleted_By)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                employee["Employee_ID"],
                employee["Employee_Name"],
                employee["Department_ID"],
                employee["Department_Name"],
                "Admin",
            ),
        )
        cursor.execute(
            "DELETE FROM workforce_analytics.employees WHERE Employee_ID = %s",
            (employee_id,),
        )
        connection.commit()
        return {
            "message": f"Employee {employee_id} deleted successfully and archived."
        }
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        connection.close()


def fetch_delete_history():
    connection = get_db_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        _ensure_delete_history_table(cursor)
        connection.commit()
        cursor.execute("""
            SELECT History_ID, Employee_ID, Employee_Name,
                   Department_ID, Department_Name, Deleted_At, Deleted_By
            FROM workforce_analytics.employee_delete_history
            ORDER BY Deleted_At DESC, History_ID DESC
        """)
        return cursor.fetchall()
    finally:
        if cursor:
            cursor.close()
        connection.close()
