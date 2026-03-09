import mysql.connector
from mysql.connector import Error
from mysql.connector.abstracts import MySQLConnectionAbstract
from mysql.connector.pooling import PooledMySQLConnection


def connect_to_mysql(host: str, user: str, password: str, database: str) -> (None | PooledMySQLConnection |
                                                                             MySQLConnectionAbstract |
                                                                             mysql.connector.MySQLConnection):
    """
    Establishes a connection to the MySQL database server.

    Args:
        host (str): The server hostname or IP address.
        user (str): The database username.
        password (str): The user's password.
        database (str): The name of the specific database to connect to.

    Returns:
        mysql.connector.MySQLConnection: The connection object if successful, None otherwise.
    """
    try:
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        if connection.is_connected():
            print("Successfully connected to MySQL server.")
            return connection

    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None


if __name__ == '__main__':

    # Usage example:
    db_connection = connect_to_mysql("localhost", "root", "admin", "world")

    if db_connection:
        db_connection.close()
        print("Connection closed.")