#!/bin/bash

# Activate virtual environment
source venv/bin/activate

# Run tests
echo "Running persona model tests..."
python -m unittest tests.test_persona_model -v

echo "Running scoring tests..."
python -m unittest tests.test_scoring -v

echo "Running integration tests..."
python -m unittest tests.test_integration -v

echo "All tests completed!"
