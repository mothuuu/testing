# SQL Injection Learning Lab

**⚠️ WARNING: This application is INTENTIONALLY VULNERABLE for educational purposes only!**

Never deploy this application on a public server. Use only in isolated, local environments for learning.

## Overview

This lab teaches SQL injection vulnerabilities through a Mafia game-themed web application. You'll learn:
- How SQL injection vulnerabilities occur
- Different types of SQL injection attacks
- How to exploit these vulnerabilities
- How to properly fix them

## Project Structure

```
.
├── vulnerable/          # Intentionally vulnerable application
│   ├── app.py          # Flask app with SQL injection flaws
│   └── database.db     # SQLite database (auto-created)
├── secure/             # Properly secured version
│   └── app.py          # Fixed version using parameterized queries
├── exploits/           # Example exploitation scripts
│   └── examples.md     # SQL injection attack examples
└── setup.sh            # Setup script
```

## Setup

### Requirements
- Python 3.7+
- pip

### Installation

```bash
# Install dependencies
pip install flask

# Run the vulnerable application
cd vulnerable
python app.py

# Access at http://localhost:5000
```

## Learning Path

1. **Explore the Application**: Browse the vulnerable app and understand its features
2. **Read the Exploits Guide**: Review `exploits/examples.md` for attack examples
3. **Practice Attacks**: Try SQL injection attacks against the vulnerable app
4. **Study the Code**: Compare `vulnerable/app.py` vs `secure/app.py`
5. **Understand Fixes**: Learn proper mitigation techniques

## Features

The Mafia Universe mock application includes:
- User login system
- Player role viewer
- Game search functionality
- Private message system
- All intentionally vulnerable to SQL injection!

## Disclaimer

This is for educational purposes only. Never attempt SQL injection against systems you don't own or don't have explicit permission to test.
