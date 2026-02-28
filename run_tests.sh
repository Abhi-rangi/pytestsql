#!/bin/bash
# Test execution script for SSMS database validation framework

# Activate virtual environment
source .venv/bin/activate

# Check if marker argument is provided
if [ -z "$1" ]; then
    echo "Running all tests..."
    pytest -v
else
    echo "Running tests with marker: $1"
    pytest -m "$1" -v
fi
