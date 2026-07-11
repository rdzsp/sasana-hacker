import os
import time

import pymysql
import pymysql.cursors


def get_connection() -> pymysql.connections.Connection:
    """Open a fresh connection, retrying briefly while MySQL is still
    starting up (container start order isn't the same as "ready for
    connections")."""
    last_error: Exception | None = None
    for _ in range(15):
        try:
            return pymysql.connect(
                host=os.environ.get("MYSQL_HOST", "mysql-blind"),
                user=os.environ.get("MYSQL_USER", "advokatama"),
                password=os.environ.get("MYSQL_PASSWORD", "advokatama"),
                database=os.environ.get("MYSQL_DATABASE", "advokatama"),
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True,
            )
        except pymysql.err.OperationalError as exc:
            last_error = exc
            time.sleep(2)
    raise last_error
