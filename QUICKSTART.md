# Quick Start Guide

Get up and running with the SQL Injection Learning Lab in 5 minutes!

## Step 1: Install Dependencies

```bash
./setup.sh
```

Or manually:
```bash
pip3 install flask
```

## Step 2: Run the Vulnerable Application

```bash
cd vulnerable
python3 app.py
```

Open your browser to `http://localhost:5000`

## Step 3: Try Your First SQL Injection

### Authentication Bypass

1. Go to the login form
2. Enter these credentials:
   - Username: `admin' OR '1'='1--`
   - Password: `anything`
3. Click Login

🎉 **You just bypassed authentication!**

### Extract Secret Roles

1. Go to "View Player Role"
2. Enter:
   - Username: `' OR '1'='1`
   - Game ID: `1`
3. Click "Get Role"

🎉 **You just extracted all players' secret roles!**

### UNION Attack to Read Private Messages

1. Go to "Search Games"
2. Enter: `' UNION SELECT id, from_user, subject, content FROM messages--`
3. Click Search

🎉 **You just read everyone's private messages using UNION injection!**

## Step 4: Understand What Happened

Open `exploits/examples.md` for detailed explanations of each attack.

## Step 5: Compare with Secure Version

```bash
cd ../secure
python3 app.py
```

Open `http://localhost:5001` and try the same attacks.

**They won't work!** The secure version uses parameterized queries.

Compare the code:
- `vulnerable/app.py` - Shows BAD practices
- `secure/app.py` - Shows GOOD practices

## Step 6: Deep Dive

Read through `exploits/examples.md` for:
- 10+ different SQL injection techniques
- Detailed explanations of why they work
- How to prevent each type
- Practice exercises

## Common Payloads to Try

| Attack Type | Payload |
|-------------|---------|
| Auth bypass | `admin' OR '1'='1--` |
| Comment injection | `admin'--` |
| Extract all data | `' OR '1'='1` |
| UNION attack | `' UNION SELECT ...--` |
| Always true | `' OR 1=1--` |

## Learning Path

1. ✅ Try each attack against vulnerable app
2. ✅ Read the SQL query that was generated
3. ✅ Understand WHY it worked
4. ✅ Try the same attack on secure app
5. ✅ Read the code to see the difference
6. ✅ Practice the exercises in examples.md

## Key Concept

**Vulnerable:**
```python
query = f"SELECT * FROM users WHERE username='{username}'"
```
→ User input becomes part of the SQL code!

**Secure:**
```python
query = "SELECT * FROM users WHERE username=?"
cursor.execute(query, (username,))
```
→ User input is treated as DATA, not code!

## Need Help?

- Read `README.md` for full documentation
- Read `exploits/examples.md` for detailed attack guides
- Compare code in `vulnerable/app.py` vs `secure/app.py`

## Remember

⚠️ **Only practice on:**
- This lab environment
- Your own applications
- Systems you have explicit permission to test

**Never** attack real websites or applications without authorization!

---

Happy learning! 🎓🔒
