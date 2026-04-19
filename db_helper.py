import datetime
import sqlite3


def get_conn():
    conn = sqlite3.connect('data/events.db')
    return conn


def setup_database():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY,
            name TEXT,
            type TEXT,
            description TEXT,
            venue TEXT,
            city TEXT,
            date TEXT,
            time TEXT,
            is_outdoor INTEGER
        )
    ''')

    # Clear existing data and insert new sample data
    c.execute('DELETE FROM events')

    today = datetime.date.today()
    day1 = today.strftime('%Y-%m-%d')
    day2 = (today + datetime.timedelta(days=1)).strftime('%Y-%m-%d')
    day3 = (today + datetime.timedelta(days=2)).strftime('%Y-%m-%d')

    events_data = [
        ("Outdoor Music Festival", "music", "Live bands all day", "Gardens by the Bay", "Singapore", day1, "18:00", 1),
        ("Art Exhibition", "art", "Modern art display", "National Gallery", "Singapore", day1, "10:00", 0),
        ("Cooking Class", "food", "Learn to cook local dishes", "Culinary Institute", "Singapore", day1, "14:00", 0),
        ("Night Safari Tour", "wildlife", "Explore wildlife at night", "Singapore Zoo", "Singapore", day1, "19:30", 1),

        ("Beach Volleyball Tournament", "sports", "Fun in the sun", "Sentosa Beach", "Singapore", day2, "09:00", 1),
        ("Indoor Rock Climbing", "sports", "Challenge your limits", "Climb Central", "Singapore", day2, "11:00", 0),
        ("Science Centre Workshop", "education", "Interactive science exhibits", "Science Centre", "Singapore", day2, "13:00", 0),
        ("Sunset Cruise", "leisure", "Enjoy the evening skyline", "Marina Bay", "Singapore", day2, "17:00", 1),

        ("Morning Yoga", "wellness", "Outdoor yoga session", "Botanic Gardens", "Singapore", day3, "07:00", 1),
        ("Movie Marathon", "entertainment", "Classic film screenings", "The Projector", "Singapore", day3, "12:00", 0),
        ("Food Fair", "food", "International cuisine stalls", "Civic District", "Singapore", day3, "17:00", 1)
    ]
    c.executemany('INSERT INTO events (name, type, description, venue, city, date, time, is_outdoor) VALUES '
                  '(?, ?, ?, ?, ?, ?, ?, ?)', events_data)
    conn.commit()
    conn.close()
    print("Database 'events.db' setup complete with sample data.")


def get_events(self, date, event_type=None):
    conn = get_conn()
    c = conn.cursor()

    try:
        if event_type:
            c.execute('SELECT * FROM events WHERE date = ? AND type = ?', (date, event_type))
        else:
            c.execute('SELECT * FROM events WHERE date = ?', (date,))

        events = c.fetchall()
        return events
    except sqlite3.Error as e:
        raise Exception(f"Database error: {str(e)}")
    finally:
        if conn:
            conn.close()

def get_schema():
    """
    Returns the database schema as a string, describing the available tables and columns.

    Returns:
        str: A string representation of the database schema.
    """
    return """
    Table: events
    Columns:
    - id (INTEGER PRIMARY KEY)
    - name TEXT
    - type TEXT
    - description TEXT
    - venue TEXT
    - city TEXT
    - date TEXT
    - time TEXT
    - is_outdoor INTEGER
    """

def format_events(events):
    # Format events
    print(f"events fetched: {events}")
    events_text = "\n".join([
        f"{e[1]} ({e[2]}): {e[3]} at {e[4]} in {e[5]} on {e[6]} at {e[7]}, "
        f"is_outdoor- {e[8]}"
        for e in events
    ]) if events else "No events available"
    return events_text


def validate_sql(sql):
    """
    Validates the generated SQL query to ensure it only contains SELECT statements.
    This prevents potentially dangerous operations like DROP, DELETE, UPDATE, or INSERT.

    Args:
        sql (str): The SQL query to validate.
    Returns:
        str: The validated SQL query.
    Raises:
        ValueError: If the SQL query contains disallowed keywords.
    """
    if not sql:
        raise ValueError("SQL query cannot be empty")
    forbidden = ["drop", "delete", "update", "insert"]

    # Basic safety checks: only SELECT queries are allowed
    if not sql.lower().startswith("select"):
        raise Exception("Only SELECT allowed")

    if any(word in sql.lower() for word in forbidden):
        raise Exception("Unsafe SQL detected")


def execute_query(sql):
    """
    Executes a validated SQL query against the SQLite database.

    Args:
        sql (str): The SQL query to execute.
    Returns:
        list or str: A list of tuples representing the query results, or an error message string.
    """
    try:
        validate_sql(sql)
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(sql)
        results = cursor.fetchall()
        return results
    except ValueError as ve:
        return f"Validation Error: {str(ve)}"
    except sqlite3.Error as sqle:
        return f"Database Error: {str(sqle)}"
    except Exception as e:
        return f"An unexpected error occurred during query execution: {str(e)}"
    finally:
        if conn:
            conn.close()
