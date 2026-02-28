# Running Jenkinsfile Locally

This guide shows you how to test your Jenkins pipeline locally without needing a Jenkins server.

## Method 1: Simple Bash Script (Recommended for Quick Testing)

Use the provided `run_local_jenkins.sh` script that mimics the Jenkins pipeline:

```bash
# Make script executable
chmod +x run_local_jenkins.sh

# Run the pipeline locally
./run_local_jenkins.sh
```

This script:
- ✅ Creates/uses virtual environment
- ✅ Installs dependencies
- ✅ Validates database connection
- ✅ Runs all tests
- ✅ Generates HTML and JUnit XML reports
- ✅ Runs tests by category

**Output:**
- Test results: `test-results/report.html`
- JUnit XML: `test-results/junit.xml`
- Test collection: `test-results/test_collection.txt`

---

## Method 2: Manual Step-by-Step Commands

Run each Jenkins stage manually:

### Step 1: Setup Environment
```bash
# Create virtual environment (if not exists)
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # macOS/Linux
# OR
.venv\Scripts\activate     # Windows

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 2: Validate Environment
```bash
python -c "from config import MYSQL_CONFIG; print('DB Config:', MYSQL_CONFIG['host'], MYSQL_CONFIG['database'])"
```

### Step 3: Test Database Connection
```bash
python -c "
from db_extract import get_connection
conn = get_connection()
print('Database connection successful!')
conn.close()
"
```

### Step 4: Run All Tests
```bash
# Create results directory
mkdir -p test-results

# Run tests with reports
pytest tests/ \
    --junitxml=test-results/junit.xml \
    --html=test-results/report.html \
    --self-contained-html \
    -v \
    --tb=short \
    --durations=10 \
    --maxfail=5
```

### Step 5: Run Tests by Category
```bash
# Primary Key tests
pytest tests/ -m primary_key -v --tb=short

# Foreign Key tests
pytest tests/ -m foreign_key -v --tb=short

# Business Rule tests
pytest tests/ -m business_rule -v --tb=short
```

### Step 6: Generate Test Summary
```bash
pytest tests/ --collect-only -q > test-results/test_collection.txt
```

---

## Method 3: Using Jenkinsfile Runner (Advanced)

Test the actual Jenkinsfile syntax and execution using Jenkinsfile Runner.

### Prerequisites
- Docker installed
- Java 11+ (for local runner)

### Option A: Using Docker (Easiest)

```bash
# Pull Jenkinsfile Runner image
docker pull jenkins/jenkinsfile-runner

# Run Jenkinsfile locally
docker run --rm \
    -v "$PWD:/workspace" \
    -w /workspace \
    jenkins/jenkinsfile-runner \
    --file Jenkinsfile
```

### Option B: Using Jenkinsfile Runner CLI

1. **Download Jenkinsfile Runner:**
```bash
# Create directory
mkdir -p jenkinsfile-runner
cd jenkinsfile-runner

# Download (check latest version at https://github.com/jenkinsci/jenkinsfile-runner)
wget https://repo.jenkins-ci.org/releases/io/jenkins/jenkinsfile-runner/jenkinsfile-runner/1.0-beta-29/jenkinsfile-runner-1.0-beta-29.jar
```

2. **Create package structure:**
```bash
mkdir -p jenkinsfile-runner/{jenkins,plugins,war}
```

3. **Download Jenkins WAR:**
```bash
cd jenkinsfile-runner/war
wget https://get.jenkins.io/war-stable/latest/jenkins.war
cd ../..
```

4. **Run:**
```bash
java -jar jenkinsfile-runner/jenkinsfile-runner-1.0-beta-29.jar \
    --file Jenkinsfile \
    --jenkins-war jenkinsfile-runner/war/jenkins.war
```

**Note:** This method is more complex and mainly useful for testing Jenkinsfile syntax, not for regular development.

---

## Method 4: Using Jenkins CLI (Requires Jenkins Server)

If you have a Jenkins server running:

```bash
# Download jenkins-cli.jar from your Jenkins server
# http://your-jenkins-url/jnlpJars/jenkins-cli.jar

# Run pipeline
java -jar jenkins-cli.jar \
    -s http://your-jenkins-url \
    -auth username:password \
    build your-job-name
```

---

## Quick Reference: All Commands in One

```bash
#!/bin/bash
# Quick local test - copy and paste into terminal

# Setup
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Validate
python -c "from config import MYSQL_CONFIG; print('DB:', MYSQL_CONFIG['database'])"
python -c "from db_extract import get_connection; conn = get_connection(); print('Connected!'); conn.close()"

# Run tests
mkdir -p test-results
pytest tests/ \
    --junitxml=test-results/junit.xml \
    --html=test-results/report.html \
    --self-contained-html \
    -v

# View results
echo "Open test-results/report.html in your browser"
```

---

## Comparing Methods

| Method | Pros | Cons | Use Case |
|--------|------|------|----------|
| **Bash Script** | Simple, fast, no dependencies | Doesn't test Jenkinsfile syntax | Daily development |
| **Manual Commands** | Full control, step-by-step | More typing | Debugging specific stages |
| **Jenkinsfile Runner** | Tests actual Jenkinsfile | Complex setup, requires Docker/Java | CI/CD validation |
| **Jenkins CLI** | Uses real Jenkins | Requires Jenkins server | Integration testing |

---

## Troubleshooting

### Virtual Environment Issues
```bash
# If venv activation fails
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
```

### Database Connection Issues
```bash
# Test connection manually
python -c "
from db_extract import get_connection
try:
    conn = get_connection()
    print('✅ Connection successful')
    conn.close()
except Exception as e:
    print(f'❌ Connection failed: {e}')
"
```

### Missing Dependencies
```bash
# Reinstall all dependencies
pip install -r requirements.txt
pip install -r requirements-ci.txt
```

### Permission Issues
```bash
# Make script executable
chmod +x run_local_jenkins.sh
```

---

## Recommended Workflow

1. **During Development:**
   - Use `run_local_jenkins.sh` for quick testing
   - Run specific test categories: `pytest -m smoke`

2. **Before Committing:**
   - Run full test suite: `pytest -v`
   - Generate report: `pytest --html=report.html --self-contained-html`

3. **Before Merging:**
   - Use Jenkinsfile Runner to validate Jenkinsfile syntax
   - Push to branch and let Jenkins run the pipeline

---

## Environment Variables

The script uses these environment variables (matching Jenkinsfile):

```bash
export PYTHON_VERSION='3.9'
export VENV_PATH="${PWD}/.venv"
export TEST_RESULTS_DIR="${PWD}/test-results"
export LOG_DIR="${PWD}/logs"
export WORKSPACE="${PWD}"
```

You can override them:
```bash
export TEST_RESULTS_DIR="/custom/path"
./run_local_jenkins.sh
```

---

## Next Steps

After running locally:
1. Check `test-results/report.html` for test results
2. Review `test_execution.log` for detailed logs
3. Fix any issues before pushing to repository
4. Let Jenkins run the pipeline automatically (if triggers configured)
