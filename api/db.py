import os
import pyodbc


def run_query(sql: str) -> dict:
    """Execute a read-only SQL query and return results as a dict."""
    conn = pyodbc.connect(os.environ["AZURE_SQL_CONNECTION_STRING"])
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description]
        rows = []
        for row in cursor.fetchall():
            rows.append([
                str(cell) if cell is not None and not isinstance(cell, (int, float, str, bool)) else cell
                for cell in row
            ])
        return {"columns": columns, "rows": rows, "row_count": len(rows)}
    finally:
        conn.close()
