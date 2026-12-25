
import json

from langchain.tools import tool

from ..db.query_executor import execute_query


@tool
def get_database_schema() -> str:
    """Get the database schema, including tables, columns, primary keys,
    and foreign key relationships.

    Use this tool when you need to understand the database structure
    before writing a SQL query.
    """
    schema_query = """
        SELECT
            c.table_name,

            STRING_AGG(
                c.column_name || ' (' || c.data_type ||
                CASE
                    WHEN c.is_nullable = 'NO' THEN ', NOT NULL'
                    ELSE ''
                END || ')',
                ', ' ORDER BY c.ordinal_position
            ) AS columns,

            COALESCE(
                (
                    SELECT STRING_AGG(kcu.column_name, ', ')
                    FROM information_schema.table_constraints AS tc
                    JOIN information_schema.key_column_usage AS kcu
                        ON tc.constraint_name = kcu.constraint_name
                        AND tc.table_schema = kcu.table_schema
                    WHERE tc.constraint_type = 'PRIMARY KEY'
                        AND tc.table_schema = c.table_schema
                        AND tc.table_name = c.table_name
                ),
                ''
            ) AS primary_keys,

            COALESCE(
                (
                    SELECT STRING_AGG(
                        kcu.column_name || ' -> ' ||
                        ccu.table_name || '.' || ccu.column_name,
                        ', '
                    )
                    FROM information_schema.table_constraints AS tc
                    JOIN information_schema.key_column_usage AS kcu
                        ON tc.constraint_name = kcu.constraint_name
                        AND tc.table_schema = kcu.table_schema
                    JOIN information_schema.constraint_column_usage AS ccu
                        ON tc.constraint_name = ccu.constraint_name
                        AND tc.table_schema = ccu.table_schema
                    WHERE tc.constraint_type = 'FOREIGN KEY'
                        AND tc.table_schema = c.table_schema
                        AND tc.table_name = c.table_name
                ),
                ''
            ) AS foreign_keys

        FROM information_schema.columns AS c
        WHERE c.table_schema = 'public'
        GROUP BY c.table_schema, c.table_name
        ORDER BY c.table_name
    """

    result = execute_query(schema_query)

    return json.dumps(
        result.rows,
        indent=2,
        default=str,
    )


@tool
def run_sql_query(query: str) -> str:
    """Execute a read-only SQL SELECT query against the database.

    Use this tool to retrieve business data.
    Only SELECT queries are allowed. Results are limited
    by the configured maximum row count.

    Args:
        query: A SQL SELECT query to execute.
    """
    result = execute_query(query)

    return json.dumps(
        {
            "columns": result.columns,
            "rows": result.rows,
            "row_count": result.row_count,
            "truncated": result.truncated,
        },
        indent=2,
        default=str,
    )

