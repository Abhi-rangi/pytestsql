#!/bin/bash
# Local script to manually run Jenkinsfile pipeline steps
# This mimics what Jenkins does, allowing you to test locally

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Running Jenkins Pipeline Locally${NC}"
echo -e "${GREEN}========================================${NC}"

# Environment variables (matching Jenkinsfile)
export PYTHON_VERSION='3.9'
export VENV_PATH="${PWD}/.venv"
export TEST_RESULTS_DIR="${PWD}/test-results"
export LOG_DIR="${PWD}/logs"
export WORKSPACE="${PWD}"

# Create directories
mkdir -p "${TEST_RESULTS_DIR}"
mkdir -p "${LOG_DIR}"

# ============================================================================
# Stage 1: Checkout (skip - we're already in the repo)
# ============================================================================
echo -e "\n${YELLOW}[Stage 1] Checkout${NC}"
echo "Skipping checkout - already in repository"

# ============================================================================
# Stage 2: Setup Environment
# ============================================================================
echo -e "\n${YELLOW}[Stage 2] Setup Environment${NC}"
if [ ! -d "${VENV_PATH}" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "${VENV_PATH}" || python -m venv "${VENV_PATH}"
else
    echo "Virtual environment already exists"
fi

echo "Activating virtual environment..."
source "${VENV_PATH}/bin/activate" || source "${VENV_PATH}/Scripts/activate"

echo "Upgrading pip..."
pip install --upgrade pip

echo "Installing dependencies..."
pip install -r requirements.txt

# ============================================================================
# Stage 3: Environment Validation
# ============================================================================
echo -e "\n${YELLOW}[Stage 3] Environment Validation${NC}"
python -c "from config import MYSQL_CONFIG; print('DB Config:', MYSQL_CONFIG['host'], MYSQL_CONFIG['database'])"

# ============================================================================
# Stage 4: Database Connection Test
# ============================================================================
echo -e "\n${YELLOW}[Stage 4] Database Connection Test${NC}"
python -c "
from db_extract import get_connection
conn = get_connection()
print('Database connection successful!')
conn.close()
"

# ============================================================================
# Stage 5: Run Tests
# ============================================================================
echo -e "\n${YELLOW}[Stage 5] Run Tests${NC}"
pytest tests/ \
    --junitxml="${TEST_RESULTS_DIR}/junit.xml" \
    --html="${TEST_RESULTS_DIR}/report.html" \
    --self-contained-html \
    -v \
    --tb=short \
    --durations=10 \
    --maxfail=5 || echo "Some tests failed, but continuing..."

echo -e "\n${GREEN}Test results saved to: ${TEST_RESULTS_DIR}${NC}"

# ============================================================================
# Stage 6: Test Categories (Parallel simulation - run sequentially)
# ============================================================================
echo -e "\n${YELLOW}[Stage 6] Test Categories${NC}"

echo "Running Primary Key tests..."
pytest tests/ -m primary_key -v --tb=short || echo "Primary key tests completed"

echo "Running Foreign Key tests..."
pytest tests/ -m foreign_key -v --tb=short || echo "Foreign key tests completed"

echo "Running Business Rule tests..."
pytest tests/ -m business_rule -v --tb=short || echo "Business rule tests completed"

# ============================================================================
# Stage 7: Generate Test Summary
# ============================================================================
echo -e "\n${YELLOW}[Stage 7] Generate Test Summary${NC}"
pytest tests/ --collect-only -q > "${TEST_RESULTS_DIR}/test_collection.txt" || true

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Pipeline execution completed!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "Test results available in: ${TEST_RESULTS_DIR}"
echo -e "Logs available in: ${LOG_DIR}"
echo -e "\nView HTML report: ${TEST_RESULTS_DIR}/report.html"
