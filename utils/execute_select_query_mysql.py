from typing import List, Dict, Any, Optional, Tuple
import mysql.connector
from mysql.connector import Error


def execute_select_query_mysql(
        connection: mysql.connector.MySQLConnection,
        query: str,
        params: Optional[Tuple[Any, ...]] = None
) -> List[Dict[str, Any]]:
    """
    Executes a SELECT query and returns the results as a list of dictionaries.

    Args:
        connection (mysql.connector.MySQLConnection): An active MySQL connection.
        query (str): The SQL SELECT statement to be executed.
        params (Optional[Tuple]): Parameters to be safely injected into the query.

    Returns:
        List[Dict[str, Any]]: A list where each element is a row represented as a dictionary.
    """
    results = []
    cursor = None
    try:
        # dictionary=True makes the cursor return rows as dicts instead of tuples
        cursor = connection.cursor(dictionary=True)

        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        results = cursor.fetchall()

    except Error as e:
        print(f"Error while executing SELECT: {e}")

    finally:
        if cursor:
            cursor.close()

    return results


if __name__ == '__main__':
    from mysql_utils import connect_to_mysql

    db_connection = connect_to_mysql("localhost", "root", "admin", "world")
    sql_query = "SELECT * FROM city LIMIT 10"
    data = execute_select_query_mysql(db_connection, sql_query)

    for row in data:
        print(row)
