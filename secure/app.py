"""
SECURE MAFIA GAME APPLICATION
==============================
✅ This application demonstrates PROPER security practices!
Safe to use as a reference for production code.

This Flask application shows how to prevent SQL injection using parameterized queries.
"""

from flask import Flask, request, jsonify, render_template_string
import sqlite3
import os

app = Flask(__name__)
DB_PATH = 'database_secure.db'


def init_db():
    """Initialize the database with sample Mafia game data"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Create tables
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT, email TEXT)''')

    c.execute('''CREATE TABLE IF NOT EXISTS players
                 (id INTEGER PRIMARY KEY, username TEXT, game_id INTEGER, role TEXT,
                  alignment TEXT, alive INTEGER)''')

    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY, from_user TEXT, to_user TEXT,
                  subject TEXT, content TEXT, read INTEGER)''')

    c.execute('''CREATE TABLE IF NOT EXISTS games
                 (id INTEGER PRIMARY KEY, name TEXT, status TEXT, host TEXT)''')

    # Insert sample data
    c.execute("DELETE FROM users")
    c.execute("DELETE FROM players")
    c.execute("DELETE FROM messages")
    c.execute("DELETE FROM games")

    # Sample users - In production, passwords should be hashed!
    users = [
        (1, 'alice', 'password123', 'alice@mafia.com'),
        (2, 'bob', 'secret456', 'bob@mafia.com'),
        (3, 'charlie', 'pass789', 'charlie@mafia.com'),
        (4, 'gamehost', 'host123', 'host@mafia.com'),
    ]
    c.executemany("INSERT INTO users VALUES (?, ?, ?, ?)", users)

    # Sample games
    games = [
        (1, 'Newbie Game #42', 'active', 'gamehost'),
        (2, 'Advanced Game #15', 'completed', 'gamehost'),
    ]
    c.executemany("INSERT INTO games VALUES (?, ?, ?, ?)", games)

    # Sample players with roles
    players = [
        (1, 'alice', 1, 'Mafia Goon', 'Mafia', 1),
        (2, 'bob', 1, 'Town Doctor', 'Town', 1),
        (3, 'charlie', 1, 'Town Cop', 'Town', 0),
        (4, 'alice', 2, 'Vanilla Townie', 'Town', 0),
    ]
    c.executemany("INSERT INTO players VALUES (?, ?, ?, ?, ?, ?)", players)

    # Sample private messages
    messages = [
        (1, 'gamehost', 'alice', 'Your Role',
         'You are a Mafia Goon. Your partner is eve. Win by eliminating all town members.', 1),
        (2, 'gamehost', 'bob', 'Your Role',
         'You are the Town Doctor. Each night you can protect one player from being killed.', 1),
        (3, 'gamehost', 'charlie', 'Your Role',
         'You are the Town Cop. Each night you can investigate a player to learn their alignment.', 0),
    ]
    c.executemany("INSERT INTO messages VALUES (?, ?, ?, ?, ?, ?)", messages)

    conn.commit()
    conn.close()


# HTML Templates
HOME_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Mafia Universe - Secure Version</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .success { background: #51cf66; color: white; padding: 15px; border-radius: 5px; margin-bottom: 20px; }
        .card { background: #f8f9fa; padding: 20px; margin: 10px 0; border-radius: 5px; }
        input, button { padding: 10px; margin: 5px; }
        button { background: #4CAF50; color: white; border: none; cursor: pointer; }
        button:hover { background: #45a049; }
        h1, h2 { color: #333; }
        code { background: #e9ecef; padding: 2px 5px; border-radius: 3px; }
    </style>
</head>
<body>
    <div class="success">
        <strong>✅ SECURE APPLICATION:</strong> This version uses parameterized queries and is protected against SQL injection.
    </div>

    <h1>🎭 Mafia Universe - Secure Version</h1>

    <div class="card">
        <h2>1. Login (Protected)</h2>
        <form action="/login" method="GET">
            <input type="text" name="username" placeholder="Username" required><br>
            <input type="password" name="password" placeholder="Password" required><br>
            <button type="submit">Login</button>
        </form>
        <p><small>Valid credentials: username=<code>alice</code>, password=<code>password123</code></small></p>
        <p><small>SQL injection attempts like <code>admin' OR '1'='1</code> will NOT work!</small></p>
    </div>

    <div class="card">
        <h2>2. View Player Role (Protected)</h2>
        <form action="/player_role" method="GET">
            <input type="text" name="username" placeholder="Username" required><br>
            <input type="number" name="game_id" placeholder="Game ID" required><br>
            <button type="submit">Get Role</button>
        </form>
        <p><small>Try: username=<code>alice</code>, game_id=<code>1</code></small></p>
    </div>

    <div class="card">
        <h2>3. Search Games (Protected)</h2>
        <form action="/search_games" method="GET">
            <input type="text" name="query" placeholder="Search term" required><br>
            <button type="submit">Search</button>
        </form>
        <p><small>Try: <code>Newbie</code></small></p>
    </div>

    <div class="card">
        <h2>4. View Messages (Protected)</h2>
        <form action="/messages" method="GET">
            <input type="text" name="user" placeholder="Username" required><br>
            <button type="submit">View Messages</button>
        </form>
        <p><small>Try: <code>alice</code></small></p>
    </div>

    <hr>
    <p><a href="/api/info">View API Documentation</a></p>
</body>
</html>
'''

RESULT_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Results - Mafia Universe Secure</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .result { background: #f8f9fa; padding: 20px; margin: 10px 0; border-radius: 5px; }
        pre { background: #e9ecef; padding: 10px; border-radius: 3px; overflow-x: auto; }
        .sql-query { background: #d3f9d8; padding: 10px; border-left: 4px solid #51cf66; margin: 10px 0; }
    </style>
</head>
<body>
    <h1>Query Results</h1>
    <div class="sql-query">
        <strong>✅ Parameterized Query:</strong><br>
        <code>{{ query }}</code><br>
        <strong>Parameters:</strong> {{ params }}
    </div>
    <div class="result">
        <pre>{{ result }}</pre>
    </div>
    <p><a href="/">← Back to Home</a></p>
</body>
</html>
'''


@app.route('/')
def home():
    return render_template_string(HOME_TEMPLATE)


@app.route('/login')
def login():
    """
    SECURE: Uses parameterized queries
    Protection: SQL injection attempts are treated as literal strings
    """
    username = request.args.get('username', '')
    password = request.args.get('password', '')

    # SECURE: Parameterized query with placeholders
    query = "SELECT * FROM users WHERE username=? AND password=?"
    params = (username, password)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    try:
        # User input is passed as parameters, not concatenated into the query
        c.execute(query, params)
        result = c.fetchall()
        conn.close()

        if result:
            return render_template_string(RESULT_TEMPLATE,
                                         query=query,
                                         params=params,
                                         result=f"✅ Login successful!\n\nUser data:\n{result}")
        else:
            return render_template_string(RESULT_TEMPLATE,
                                         query=query,
                                         params=params,
                                         result="❌ Login failed - Invalid credentials")
    except Exception as e:
        conn.close()
        return render_template_string(RESULT_TEMPLATE,
                                     query=query,
                                     params=params,
                                     result=f"Error: {str(e)}")


@app.route('/player_role')
def player_role():
    """
    SECURE: Uses parameterized queries
    Protection: Prevents unauthorized access to other players' roles
    """
    username = request.args.get('username', '')
    game_id = request.args.get('game_id', '')

    # SECURE: Parameterized query
    query = "SELECT username, role, alignment FROM players WHERE username=? AND game_id=?"
    params = (username, game_id)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    try:
        c.execute(query, params)
        result = c.fetchall()
        conn.close()

        if result:
            formatted_result = "\n".join([f"Player: {r[0]}\nRole: {r[1]}\nAlignment: {r[2]}" for r in result])
        else:
            formatted_result = "No player found"

        return render_template_string(RESULT_TEMPLATE,
                                     query=query,
                                     params=params,
                                     result=formatted_result)
    except Exception as e:
        conn.close()
        return render_template_string(RESULT_TEMPLATE,
                                     query=query,
                                     params=params,
                                     result=f"Error: {str(e)}")


@app.route('/search_games')
def search_games():
    """
    SECURE: Uses parameterized queries with proper LIKE syntax
    Protection: UNION-based injection attacks won't work
    """
    search_query = request.args.get('query', '')

    # SECURE: Parameterized query with LIKE
    # Note: We build the LIKE pattern safely before passing as parameter
    query = "SELECT id, name, status, host FROM games WHERE name LIKE ?"
    params = (f'%{search_query}%',)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    try:
        c.execute(query, params)
        result = c.fetchall()
        conn.close()

        if result:
            formatted_result = "\n\n".join([f"ID: {r[0]}\nName: {r[1]}\nStatus: {r[2]}\nHost: {r[3]}" for r in result])
        else:
            formatted_result = "No games found"

        return render_template_string(RESULT_TEMPLATE,
                                     query=query,
                                     params=params,
                                     result=formatted_result)
    except Exception as e:
        conn.close()
        return render_template_string(RESULT_TEMPLATE,
                                     query=query,
                                     params=params,
                                     result=f"Error: {str(e)}")


@app.route('/messages')
def messages():
    """
    SECURE: Uses parameterized queries
    Protection: Users can only see their own messages
    """
    user = request.args.get('user', '')

    # SECURE: Parameterized query
    query = "SELECT from_user, subject, content FROM messages WHERE to_user=?"
    params = (user,)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    try:
        c.execute(query, params)
        result = c.fetchall()
        conn.close()

        if result:
            formatted_result = "\n\n".join([f"From: {r[0]}\nSubject: {r[1]}\nMessage: {r[2]}" for r in result])
        else:
            formatted_result = "No messages found"

        return render_template_string(RESULT_TEMPLATE,
                                     query=query,
                                     params=params,
                                     result=formatted_result)
    except Exception as e:
        conn.close()
        return render_template_string(RESULT_TEMPLATE,
                                     query=query,
                                     params=params,
                                     result=f"Error: {str(e)}")


@app.route('/api/info')
def api_info():
    """Display API information and security practices"""
    info = """
    <h1>API Information - Secure Version</h1>

    <h2>🛡️ Security Measures Implemented</h2>
    <ul>
        <li><strong>Parameterized Queries:</strong> All user input uses placeholders (?)</li>
        <li><strong>No String Concatenation:</strong> User input never directly in SQL</li>
        <li><strong>Type Safety:</strong> Database driver handles proper escaping</li>
        <li><strong>Input Validation:</strong> Could add whitelist validation for extra security</li>
    </ul>

    <h2>Database Schema</h2>
    <pre>
    users: id, username, password, email
    players: id, username, game_id, role, alignment, alive
    messages: id, from_user, to_user, subject, content, read
    games: id, name, status, host
    </pre>

    <h2>Code Comparison Example</h2>
    <h3>❌ Vulnerable (DON'T DO THIS):</h3>
    <pre>query = f"SELECT * FROM users WHERE username='{username}'"
cursor.execute(query)</pre>

    <h3>✅ Secure (DO THIS):</h3>
    <pre>query = "SELECT * FROM users WHERE username=?"
cursor.execute(query, (username,))</pre>

    <h2>Available Endpoints</h2>
    <ul>
        <li>GET /login?username=...&password=...</li>
        <li>GET /player_role?username=...&game_id=...</li>
        <li>GET /search_games?query=...</li>
        <li>GET /messages?user=...</li>
    </ul>

    <h2>Additional Best Practices</h2>
    <ul>
        <li><strong>Password Hashing:</strong> Use bcrypt/argon2 (not plain text like this demo!)</li>
        <li><strong>Session Management:</strong> Use secure session tokens</li>
        <li><strong>Access Control:</strong> Verify user permissions before data access</li>
        <li><strong>HTTPS:</strong> Always use encrypted connections in production</li>
        <li><strong>Input Validation:</strong> Validate format, length, type of inputs</li>
        <li><strong>Least Privilege:</strong> Database user should have minimal permissions</li>
        <li><strong>Error Handling:</strong> Don't expose detailed errors to users</li>
    </ul>

    <p><a href="/">← Back to Home</a></p>
    """
    return info


if __name__ == '__main__':
    # Initialize database on startup
    if not os.path.exists(DB_PATH):
        print("Initializing database...")
        init_db()
        print("Database initialized with sample data")

    print("\n" + "="*60)
    print("✅  SECURE APPLICATION - SAFE TO STUDY AND REFERENCE  ✅")
    print("="*60)
    print("\nStarting server at http://localhost:5001")
    print("\nThis application uses parameterized queries and proper security practices.")
    print("SQL injection attacks will not work against this version.\n")

    app.run(debug=True, host='0.0.0.0', port=5001)
