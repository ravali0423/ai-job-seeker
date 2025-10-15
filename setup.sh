#!/bin/bash

# Create and activate virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# Create necessary directories
mkdir -p uploads
mkdir -p vector_db

echo "Setup complete! Run 'source venv/bin/activate' to activate the virtual environment"
echo "Then run 'uvicorn main:app --reload' to start the server"
