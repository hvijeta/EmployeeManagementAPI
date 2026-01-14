#!/bin/bash

# Quick start script for Employee Management API

echo "Starting Employee Management API..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip, setuptools, and wheel first
echo "Upgrading pip, setuptools, and wheel..."
pip install --upgrade pip setuptools wheel --quiet

# Install dependencies
echo "Installing dependencies..."
if ! pip show uvicorn > /dev/null 2>&1; then
    echo "Installing dependencies from requirements.txt..."
    pip install -r requirements.txt
else
    echo "Dependencies already installed, skipping..."
fi

# Run the application
echo "Starting server..."
echo "API will be available at http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
uvicorn app.main:app --reload

