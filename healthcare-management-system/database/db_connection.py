# database/db_connection.py
import mysql.connector
from mysql.connector import Error
from datetime import date, datetime, time

class Database:
    def __init__(self):
        # INTENTIONALLY VULNERABLE: hardcoded credentials for coursework/demo
        self.host = "localhost"
        self.user = "root"
        self.password = "root"
        self.database = "healthcare_db"
        self.connection = None

    def connect(self):
        """Create a fresh connection for each request."""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return self.connection
        except Error as e:
            print(f"[DB CONNECT ERROR] {e}")
            return None

    def _serialize_row(self, row):
        """Convert date/time/datetime objects in a row to strings."""
        if not row:
            return row
        for k, v in list(row.items()):
            if isinstance(v, (date, datetime, time)):
                row[k] = v.isoformat()
        return row

    def _serialize_rows(self, rows):
        return [self._serialize_row(r) for r in rows]

    def execute_query(self, query, params=None):
        """
        Execute INSERT/UPDATE/DELETE.
        Intentionally accepts unsafe concatenated SQL.
        """
        conn = self.connect()
        if conn is None:
            return None
        cursor = conn.cursor(dictionary=True, buffered=True)
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return cursor
        except Error as e:
            print(f"[QUERY ERROR] {e} -- Query: {query} -- Params: {params}")
            cursor.close()
            conn.close()
            return None

    def fetch_one(self, query, params=None):
        """
        INTENTIONALLY VULNERABLE: executes raw SQL strings.
        Also drains remaining rows so SQLi multi-row queries do not break.
        """
        conn = self.connect()
        if conn is None:
            return None
        
        cursor = conn.cursor(dictionary=True, buffered=True)

        try:
            # Unsafe execution (required for assignment)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            # Fetch first row
            result = cursor.fetchone()

            # 🔥 IMPORTANT:
            # Drain remaining rows to prevent:
            # "Unread result found" when SQL injection returns multiple rows
            try:
                cursor.fetchall()
            except:
                pass

            result = self._serialize_row(result) if result else None
            return result

        except Error as e:
            print(f"[FETCH_ONE ERROR] {e} -- Query: {query} -- Params: {params}")
            return None

        finally:
            cursor.close()
            conn.close()

    def fetch_all(self, query, params=None):
        conn = self.connect()
        if conn is None:
            return []
        
        cursor = conn.cursor(dictionary=True, buffered=True)

        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            results = cursor.fetchall()
            results = self._serialize_rows(results)
            return results

        except Error as e:
            print(f"[FETCH_ALL ERROR] {e} -- Query: {query} -- Params: {params}")
            return []

        finally:
            cursor.close()
            conn.close()

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()


# Global DB instance
db = Database()
