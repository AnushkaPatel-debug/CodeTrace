#!/usr/bin/env bash

set -euo pipefail

# Define demo repository location
DEMO_DIR="${CODETRACE_HOST_REPO:-$HOME/Desktop/CodeTrace-demo}"

# Protect existing files
if [ -e "$DEMO_DIR" ]; then
    echo "Demo directory already exists: $DEMO_DIR"
    echo "No existing files were modified."
    exit 0
fi

mkdir -p "$DEMO_DIR"
cd "$DEMO_DIR"

# Initialize Git repository
git init -b main

# Configure local Git identity
git config user.name "CodeTrace Demo"
git config user.email "demo@codetrace.example"

# Create initial Python application
cat > sample.py <<'EOF'
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()

def refund():
    return 50
EOF

# Create first commit
git add sample.py
git commit -m "Initial payment system"

# Modify payment function
cat > sample.py <<'EOF'
def payment():
    return 200

def checkout():
    return payment()

def place_order():
    return checkout()

def refund():
    return 50
EOF

# Create second commit
git add sample.py
git commit -m "Modify payment function"

echo "Demo repository created successfully."
echo "Location: $DEMO_DIR"

git log --oneline -2