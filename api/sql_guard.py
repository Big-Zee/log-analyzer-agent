import re


_DANGEROUS = re.compile(
    r'\b(DROP|DELETE|UPDATE|INSERT|TRUNCATE|ALTER|CREATE|EXEC|EXECUTE|MERGE|GRANT|REVOKE|DENY)\b'
    r'|xp_|sp_',
    re.IGNORECASE,
)

_ALLOWED_TABLES = re.compile(
    r'\bFROM\s+(dbo\.soc_logs|soc_logs)\b',
    re.IGNORECASE,
)

_ANY_FROM = re.compile(r'\bFROM\s+(\S+)', re.IGNORECASE)


def validate_sql(sql: str) -> str:
    """Validate that sql is a safe, read-only SELECT against dbo.soc_logs.

    Returns the original sql string if all checks pass.
    Raises ValueError with a descriptive message on any violation.
    """
    if len(sql) > 2000:
        raise ValueError("SQL query exceeds 2000 character limit.")

    stripped = sql.strip()
    if not stripped.upper().startswith("SELECT"):
        raise ValueError("Only SELECT statements are permitted.")

    if _DANGEROUS.search(sql):
        raise ValueError("Query contains a prohibited keyword or pattern.")

    # Allow a single trailing semicolon (statement terminator) but block stacked queries
    sql_no_trailing = sql.rstrip().rstrip(";").rstrip()
    if ";" in sql_no_trailing:
        raise ValueError("Stacked queries (semicolons) are not permitted.")

    if "--" in sql or "/*" in sql:
        raise ValueError("SQL comments are not permitted.")

    # Check every FROM clause references only soc_logs
    for match in _ANY_FROM.finditer(sql):
        table_ref = match.group(1).rstrip(")").strip("[]\"'`")
        normalized = table_ref.lower()
        if normalized not in ("soc_logs", "dbo.soc_logs"):
            raise ValueError(
                f"Queries may only reference dbo.soc_logs, got: {table_ref}"
            )

    return sql
