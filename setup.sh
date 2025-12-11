#!/bin/bash

echo "================================================"
echo "  SQL Injection Learning Lab - Setup Script"
echo "================================================"
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check for pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3."
    exit 1
fi

echo "✅ pip3 found"
echo ""

# Install Flask
echo "📦 Installing Flask..."
pip3 install flask

if [ $? -eq 0 ]; then
    echo "✅ Flask installed successfully"
else
    echo "❌ Failed to install Flask"
    exit 1
fi

echo ""
echo "================================================"
echo "  Setup Complete!"
echo "================================================"
echo ""
echo "To run the VULNERABLE application (for learning):"
echo "  cd vulnerable"
echo "  python3 app.py"
echo "  Open http://localhost:5000"
echo ""
echo "To run the SECURE application (for comparison):"
echo "  cd secure"
echo "  python3 app.py"
echo "  Open http://localhost:5001"
echo ""
echo "Read exploits/examples.md for SQL injection techniques!"
echo ""
echo "⚠️  REMINDER: The vulnerable app is for education only."
echo "    Never deploy it on a public server!"
echo ""
