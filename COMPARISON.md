# Vulnerable vs Secure Code Comparison

This document shows side-by-side comparisons of vulnerable and secure code patterns.

## 1. Authentication Query

### ❌ Vulnerable Code

```python
username = request.args.get('username', '')
password = request.args.get('password', '')

# DANGER: String concatenation with user input
query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"

cursor.execute(query)
```

**Problem:** User input is directly embedded into the SQL string.

**Attack:** Username: `admin' OR '1'='1--`

**Resulting Query:**
```sql
SELECT * FROM users WHERE username='admin' OR '1'='1--' AND password='anything'
```

**Result:** Authentication bypassed! The `OR '1'='1'` makes the condition always true.

---

### ✅ Secure Code

```python
username = request.args.get('username', '')
password = request.args.get('password', '')

# SAFE: Parameterized query with placeholders
query = "SELECT * FROM users WHERE username=? AND password=?"

cursor.execute(query, (username, password))
```

**Why it's safe:** The `?` placeholders tell the database that these are DATA values, not SQL code. The database driver properly escapes any special characters.

**Attack attempt:** Username: `admin' OR '1'='1--`

**Actual Query Executed:**
```sql
SELECT * FROM users WHERE username='admin'' OR ''1''=''1--' AND password='anything'
```

**Result:** Login fails - the database looks for a user literally named `admin' OR '1'='1--`

---

## 2. Data Retrieval Query

### ❌ Vulnerable Code

```python
username = request.args.get('username', '')
game_id = request.args.get('game_id', '')

# DANGER: String interpolation
query = f"SELECT username, role, alignment FROM players WHERE username='{username}' AND game_id={game_id}"

cursor.execute(query)
```

**Attack:** Username: `' OR '1'='1`, Game ID: `1`

**Resulting Query:**
```sql
SELECT username, role, alignment FROM players WHERE username='' OR '1'='1' AND game_id=1
```

**Result:** Returns ALL players' roles in game 1.

---

### ✅ Secure Code

```python
username = request.args.get('username', '')
game_id = request.args.get('game_id', '')

# SAFE: Parameterized query
query = "SELECT username, role, alignment FROM players WHERE username=? AND game_id=?"

cursor.execute(query, (username, game_id))
```

**Why it's safe:** Both string and numeric inputs are safely parameterized.

**Attack attempt:** Same as above

**Result:** No matches found - it looks for a player literally named `' OR '1'='1`

---

## 3. Search Query with LIKE

### ❌ Vulnerable Code

```python
search_query = request.args.get('query', '')

# DANGER: User input in LIKE pattern
query = f"SELECT id, name, status, host FROM games WHERE name LIKE '%{search_query}%'"

cursor.execute(query)
```

**Attack:** `' UNION SELECT id, role, alignment, username FROM players--`

**Resulting Query:**
```sql
SELECT id, name, status, host FROM games WHERE name LIKE '%' UNION SELECT id, role, alignment, username FROM players--%'
```

**Result:** Returns game data AND all player roles!

---

### ✅ Secure Code

```python
search_query = request.args.get('query', '')

# SAFE: Build LIKE pattern safely, then parameterize
query = "SELECT id, name, status, host FROM games WHERE name LIKE ?"

cursor.execute(query, (f'%{search_query}%',))
```

**Why it's safe:** The LIKE pattern is built in Python (safe), then passed as a parameter.

**Attack attempt:** Same as above

**Result:** Searches for games containing the literal string `' UNION SELECT...`

---

## 4. Different Database Syntax

### MySQL / MariaDB

**Parameterized:**
```python
cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
```

Note: Use `%s` for all types (not `%d` for integers)

### PostgreSQL (psycopg2)

**Parameterized:**
```python
cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
```

### SQLite (python sqlite3)

**Parameterized:**
```python
cursor.execute("SELECT * FROM users WHERE username=?", (username,))
```

### Microsoft SQL Server (pyodbc)

**Parameterized:**
```python
cursor.execute("SELECT * FROM users WHERE username=?", (username,))
```

---

## 5. Using ORMs (Recommended for Production)

ORMs (Object-Relational Mappers) typically use parameterized queries under the hood.

### SQLAlchemy

```python
from sqlalchemy import create_engine, text

# SAFE: Using bound parameters
engine = create_engine('sqlite:///database.db')
with engine.connect() as conn:
    result = conn.execute(
        text("SELECT * FROM users WHERE username=:username"),
        {"username": username}
    )
```

Or better yet, use ORM syntax:

```python
user = session.query(User).filter_by(username=username).first()
```

### Django ORM

```python
# SAFE: Django ORM automatically uses parameterized queries
User.objects.filter(username=username)
```

### Peewee

```python
# SAFE: Peewee uses parameterized queries
User.select().where(User.username == username)
```

---

## 6. Multiple Parameters

### ❌ Vulnerable

```python
# DANGER: Multiple concatenations
query = f"""
    SELECT * FROM players
    WHERE username='{username}'
    AND game_id={game_id}
    AND alive={alive}
"""
```

### ✅ Secure

```python
# SAFE: Multiple parameters
query = "SELECT * FROM players WHERE username=? AND game_id=? AND alive=?"
cursor.execute(query, (username, game_id, alive))
```

---

## 7. Dynamic Column Names (Advanced)

Sometimes you need dynamic column names (e.g., for sorting). Parameters don't work for column/table names.

### ❌ Vulnerable

```python
sort_by = request.args.get('sort', 'name')

# DANGER: Column name from user input
query = f"SELECT * FROM games ORDER BY {sort_by}"
```

**Attack:** `sort=name; DROP TABLE games--`

### ✅ Secure (Whitelist Approach)

```python
sort_by = request.args.get('sort', 'name')

# SAFE: Whitelist allowed columns
ALLOWED_COLUMNS = ['name', 'status', 'id']

if sort_by not in ALLOWED_COLUMNS:
    sort_by = 'name'  # Default

query = f"SELECT * FROM games ORDER BY {sort_by}"
cursor.execute(query)
```

**Why it's safe:** User input is validated against a whitelist before being used.

---

## 8. IN Clauses

### ❌ Vulnerable

```python
ids = request.args.get('ids', '')  # e.g., "1,2,3"

# DANGER: Building IN clause from user input
query = f"SELECT * FROM games WHERE id IN ({ids})"
```

### ✅ Secure

```python
ids = request.args.get('ids', '')  # e.g., "1,2,3"

# SAFE: Validate, then build parameterized query
id_list = [int(x.strip()) for x in ids.split(',') if x.strip().isdigit()]

if not id_list:
    return "Invalid IDs"

# Build placeholders
placeholders = ','.join(['?' for _ in id_list])
query = f"SELECT * FROM games WHERE id IN ({placeholders})"

cursor.execute(query, id_list)
```

**Why it's safe:**
1. Input is validated (only digits)
2. Placeholders are generated programmatically
3. Values are passed as parameters

---

## Key Takeaways

| ❌ Never Do This | ✅ Always Do This |
|------------------|-------------------|
| `f"SELECT * FROM users WHERE id={id}"` | `cursor.execute("SELECT * FROM users WHERE id=?", (id,))` |
| `"SELECT * FROM users WHERE name='" + name + "'"` | `cursor.execute("SELECT * FROM users WHERE name=?", (name,))` |
| `"SELECT * FROM users WHERE id=%s" % id` | `cursor.execute("SELECT * FROM users WHERE id=?", (id,))` |
| `.format()` with SQL | Parameterized queries |
| String concatenation | Parameterized queries |

## Defense in Depth

Parameterized queries are your PRIMARY defense, but also:

1. **Input Validation**: Validate type, format, length
2. **Least Privilege**: Database users should have minimal permissions
3. **WAF**: Web Application Firewall can catch common patterns
4. **Error Handling**: Don't expose detailed errors to users
5. **Monitoring**: Log and alert on suspicious patterns
6. **Stored Procedures**: Can provide an extra layer (but still use parameters!)

---

## Practice Exercise

Convert this vulnerable code to secure code:

```python
def search_users(email_domain, min_age, sort_by):
    # VULNERABLE CODE - FIX THIS!
    query = f"""
        SELECT * FROM users
        WHERE email LIKE '%@{email_domain}'
        AND age >= {min_age}
        ORDER BY {sort_by}
    """
    cursor.execute(query)
    return cursor.fetchall()
```

<details>
<summary>Click for solution</summary>

```python
def search_users(email_domain, min_age, sort_by):
    # Validate sort_by against whitelist
    ALLOWED_SORT = ['username', 'email', 'age', 'id']
    if sort_by not in ALLOWED_SORT:
        sort_by = 'username'

    # Validate min_age is numeric
    try:
        min_age = int(min_age)
    except ValueError:
        return []

    # Use parameterized query for email_domain
    query = f"""
        SELECT * FROM users
        WHERE email LIKE ?
        AND age >= ?
        ORDER BY {sort_by}
    """

    cursor.execute(query, (f'%@{email_domain}', min_age))
    return cursor.fetchall()
```

Note:
- `email_domain` and `min_age` are parameterized
- `sort_by` is whitelisted (can't be parameterized as it's a column name)
- Input validation on `min_age`

</details>

---

**Remember:** When in doubt, parameterize! It's the single most effective defense against SQL injection.
