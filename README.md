# SSMS Database Testing Framework

A standardized pytest-based testing framework for validating SSMS (Student School Management System) database integrity, relationships, and business rules.

## Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Test Categories](#test-categories)
- [Fixtures](#fixtures)
- [Running Tests Locally](#running-tests-locally)
- [Test Execution Logs](#test-execution-logs)
- [Reports](#reports)
- [Jenkins Pipeline](#jenkins-pipeline)
  - [Running Jenkins Pipeline Locally](#running-jenkins-pipeline-locally)
  - [When Does the Pipeline Run?](#when-does-the-pipeline-run)
  - [Jenkins Setup](#jenkins-setup)
- [Test Utilities](#test-utilities)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [CI/CD Integration](#cicd-integration)

## Features

- **Comprehensive Test Coverage**: 34+ tests covering primary keys, foreign keys, business rules, data quality, relationships, and constraints
- **Test Categorization**: Markers for organizing tests by type (primary_key, foreign_key, business_rule, etc.)
- **CI/CD Ready**: Jenkins pipeline configuration included with parallel test execution
- **Logging & Reporting**: Detailed test execution logs and HTML reports
- **Standardized Fixtures**: Reusable fixtures for database connections and test utilities
- **Helper Scripts**: Convenient shell scripts for test execution

## Project Structure

```
pytestSQL/
├── tests/
│   ├── __init__.py
│   ├── test_ssms_validation.py    # Main test suite (34 tests)
│   └── utils.py                    # Test utilities and helpers
├── conftest.py                     # Pytest fixtures and configuration
├── config.py                       # Database configuration
├── db_extract.py                   # Database utilities
├── pytest.ini                      # Pytest configuration
├── requirements.txt                # Python dependencies
├── requirements-ci.txt             # CI/CD dependencies
├── Jenkinsfile                     # Jenkins pipeline
├── run_tests.sh                    # Test execution helper script
├── run_local_jenkins.sh            # Run Jenkins pipeline locally
├── .env                            # Environment variables (not committed)
├── JENKINS_TRIGGERS.md             # Jenkins trigger configuration guide
├── LOCAL_JENKINS_TESTING.md        # Local Jenkins testing guide
└── README.md                       # This file
```

## Quick Start

### Prerequisites

- Python 3.9+ (tested with Python 3.14)
- MySQL/MariaDB database server
- Virtual environment (recommended)

### Setup

1. **Clone and Navigate**
   ```bash
   cd pytestSQL
   ```

2. **Create Virtual Environment** (if not already created)
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Configure Database Connection**
   Create a `.env` file in the project root with your database credentials:
   ```env
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DATABASE=SSMS
   ```
   **Note**: The `.env` file should not be committed to version control.

5. **Verify Database Connection**
   ```bash
   python -c "from db_extract import get_connection; conn = get_connection(); print('Connection successful!'); conn.close()"
   ```

6. **Run Tests**
   ```bash
   # Using the helper script (recommended)
   ./run_tests.sh                    # Run all tests
   ./run_tests.sh smoke              # Run smoke tests
   ./run_tests.sh primary_key        # Run primary key tests
   
   # Or directly with pytest (ensure venv is activated)
   source .venv/bin/activate
   pytest                            # Run all tests
   pytest -m smoke                   # Run smoke tests
   pytest --html=report.html --self-contained-html  # Generate HTML report
   ```

## Test Categories

Tests are organized using pytest markers:

- `@pytest.mark.primary_key` - Primary key uniqueness tests
- `@pytest.mark.foreign_key` - Foreign key integrity tests
- `@pytest.mark.business_rule` - Business rule validation tests
- `@pytest.mark.data_quality` - Data quality validation tests
- `@pytest.mark.relationship` - Relationship integrity tests
- `@pytest.mark.circular_reference` - Circular reference tests
- `@pytest.mark.bit_field` - Bit field validation tests
- `@pytest.mark.date_time` - Date/time validation tests
- `@pytest.mark.smoke` - Critical path tests (run first)
- `@pytest.mark.regression` - Full regression suite
- `@pytest.mark.slow` - Slow running tests

## Fixtures

### Available Fixtures

1. **`mysql_conn`** (session-scoped)
   - Single MySQL connection reused across all tests
   - Automatically closed after all tests complete

2. **`mysql_cursor`** (function-scoped)
   - Database cursor for executing queries
   - Automatically closed after each test

3. **`test_start_time`** (function-scoped)
   - Captures test start time for performance tracking

4. **`test_logger`** (function-scoped, autouse)
   - Automatically logs test execution start/end
   - Logs test duration and results

5. **`db_info`** (session-scoped)
   - Database metadata (name, version, connection time)

6. **`clean_test_data`** (function-scoped)
   - Provides transaction rollback capability for tests that modify data

## Jenkins Pipeline

The `Jenkinsfile` provides a complete CI/CD pipeline with:

- **Environment Setup**: Python virtual environment creation
- **Database Connection Testing**: Validates database connectivity
- **Test Execution**: Runs full test suite with parallel execution
- **Test Categorization**: Runs tests by category in parallel
- **Reporting**: Generates JUnit XML and HTML reports
- **Email Notifications**: Sends build status notifications

### Running Jenkins Pipeline Locally

**Test the Jenkins pipeline locally** without needing a Jenkins server using the `run_local_jenkins.sh` script:

```bash
# Make script executable (first time only)
chmod +x run_local_jenkins.sh

# Run the complete Jenkins pipeline locally
./run_local_jenkins.sh
```

This script:
- ✅ Sets up Python virtual environment
- ✅ Installs all dependencies
- ✅ Validates database connection
- ✅ Runs all test stages
- ✅ Generates HTML and JUnit XML reports
- ✅ Runs tests by category (primary_key, foreign_key, business_rule)
- ✅ Creates test summary

**Output:**
- Test results: `test-results/report.html` (open in browser)
- JUnit XML: `test-results/junit.xml`
- Test collection: `test-results/test_collection.txt`
- Execution logs: `test_execution.log`

**Quick Test:**
```bash
cd /Users/abhishek/Documents/pytestSQL
./run_local_jenkins.sh
```

For more details and alternative methods, see **[LOCAL_JENKINS_TESTING.md](LOCAL_JENKINS_TESTING.md)**.

### When Does the Pipeline Run?

**By default, the pipeline has NO automatic triggers** - it only runs when manually triggered via "Build Now" in Jenkins.

To enable automatic triggers, see **[JENKINS_TRIGGERS.md](JENKINS_TRIGGERS.md)** for detailed configuration options:

- **Poll SCM**: Check repository periodically for changes
- **Webhook**: Trigger immediately on push (recommended)
- **Cron Schedule**: Run at specific times
- **Upstream Jobs**: Trigger after other jobs complete

**Quick Example** - Add to Jenkinsfile to poll every 15 minutes:
```groovy
triggers {
    pollSCM('H/15 * * * *')
}
```

### Jenkins Setup

1. **Install required Jenkins plugins:**
   - Pipeline
   - HTML Publisher
   - JUnit
   - Email Extension
   - GitHub/GitLab plugin (for webhooks)

2. **Configure Jenkins job:**
   - Create a new Pipeline job
   - Point to your repository
   - Configure build triggers (see JENKINS_TRIGGERS.md)

3. **Set environment variables in Jenkins:**
   - Go to: Job → Configure → Environment variables
   - Add:
     - `MYSQL_HOST`
     - `MYSQL_PORT`
     - `MYSQL_USER`
     - `MYSQL_PASSWORD`
     - `MYSQL_DATABASE`
   
   Or use Jenkins Credentials plugin for secure storage.

## Running Tests Locally

### Using the Helper Script

The `run_tests.sh` script automatically activates the virtual environment and runs tests:

```bash
# Run all tests
./run_tests.sh

# Run tests by marker
./run_tests.sh smoke
./run_tests.sh primary_key
./run_tests.sh foreign_key
./run_tests.sh business_rule
./run_tests.sh data_quality
```

### Direct pytest Commands

**Important**: Always activate the virtual environment first:
```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

Then run pytest commands:

```bash
# Run all tests
pytest

# Run smoke tests only (2 critical tests)
pytest -m smoke

# Run specific test categories
pytest -m primary_key      # 8 tests
pytest -m foreign_key      # 9 tests
pytest -m business_rule    # 5 tests
pytest -m data_quality     # 4 tests
pytest -m relationship     # 2 tests
pytest -m bit_field        # 3 tests
pytest -m date_time        # 2 tests

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_ssms_validation.py

# Run specific test function
pytest tests/test_ssms_validation.py::test_user_userid_is_unique

# Run with detailed output
pytest -v -s

# Run and stop on first failure
pytest -x

# Run last failed tests
pytest --lf

# Run tests in parallel (faster execution)
pytest -n auto

# Generate HTML report
pytest --html=report.html --self-contained-html

# Generate JUnit XML (for CI/CD)
pytest --junitxml=test-results/junit.xml
```

### Common Test Execution Patterns

```bash
# Quick smoke test before committing
pytest -m smoke -v

# Full regression suite
pytest -v

# Generate comprehensive report
pytest --html=report.html --self-contained-html --cov=. --cov-report=html

# Run tests with timeout (useful for CI)
pytest --timeout=300
```

## Test Execution Logs

Test execution logs are written to:
- **Console output**: Real-time logging with timestamps and colored output
- **Log file**: `test_execution.log` (created automatically)

Log format includes:
- Test start/end times
- Test duration
- Pass/fail status
- Database connection information

## Reports

### HTML Report
Generate a comprehensive HTML report:
```bash
pytest --html=report.html --self-contained-html
```
The report includes:
- Test execution summary
- Pass/fail status for each test
- Execution duration
- Error details for failed tests
- Slowest tests identification

### JUnit XML Report
For CI/CD integration:
```bash
pytest --junitxml=test-results/junit.xml
```

### Coverage Report
If pytest-cov is installed:
```bash
pytest --cov=. --cov-report=html --cov-report=term-missing
```
Coverage report available at: `htmlcov/index.html`

### Report Locations
- **HTML Report**: `report.html` (root directory)
- **JUnit XML**: `test-results/junit.xml` (created by Jenkins)
- **Coverage Report**: `htmlcov/index.html` (if coverage is enabled)

## Best Practices

1. **Use Fixtures**: Always use `mysql_conn` fixture instead of creating connections manually
2. **Test Isolation**: Tests should be independent and not rely on execution order
3. **Clear Assertions**: Use descriptive assertion messages
4. **Mark Tests**: Categorize tests with appropriate markers
5. **Logging**: Use the test_logger fixture for consistent logging

## Troubleshooting

### Common Issues

#### "No tests collected" or "collected 0 items"
**Problem**: Virtual environment not activated or pytest not installed

**Solution**:
```bash
# Activate virtual environment
source .venv/bin/activate

# Verify pytest is installed
pip list | grep pytest

# Reinstall if needed
pip install -r requirements.txt
```

#### Database Connection Errors
**Problem**: Cannot connect to MySQL database

**Solutions**:
1. Verify `.env` file exists and has correct credentials:
   ```bash
   cat .env
   ```

2. Test database connection manually:
   ```bash
   python -c "from db_extract import get_connection; get_connection()"
   ```

3. Check MySQL server is running:
   ```bash
   # macOS/Linux
   mysqladmin ping -h localhost
   
   # Or check service status
   brew services list | grep mysql  # macOS with Homebrew
   ```

4. Verify network connectivity:
   ```bash
   telnet <MYSQL_HOST> <MYSQL_PORT>
   ```

#### "ERROR: file or directory not found: #"
**Problem**: Comment in command line was misinterpreted

**Solution**: Run commands separately, don't include comments on the same line:
```bash
# Wrong
pytest -m smoke  # Run smoke tests

# Correct
pytest -m smoke
```

#### Import Errors
**Problem**: Module not found errors

**Solution**:
```bash
# Ensure you're in the project root
cd /path/to/pytestSQL

# Verify Python path includes current directory
export PYTHONPATH=.

# Or use pytest.ini which sets pythonpath = .
```

#### Test Failures
**Problem**: Tests are failing

**Solutions**:
1. Check `test_execution.log` for detailed error messages
2. Review HTML report: `report.html`
3. Verify database schema matches expected structure
4. Check database data integrity
5. Run tests individually to isolate issues:
   ```bash
   pytest tests/test_ssms_validation.py::test_user_userid_is_unique -v
   ```

#### Jenkins Pipeline Issues

**Problem**: Pipeline fails or tests don't run

**Solutions**:
1. Check Jenkins console output for detailed error messages
2. Verify all required plugins are installed:
   - Pipeline
   - HTML Publisher
   - JUnit
   - Email Extension
3. Ensure environment variables are set in Jenkins:
   - Go to Jenkins → Manage Jenkins → Configure System
   - Set environment variables or use credentials plugin
4. Check Jenkins agent has Python and MySQL client installed
5. Verify database is accessible from Jenkins agent

#### Permission Denied for run_tests.sh
**Problem**: Cannot execute helper script

**Solution**:
```bash
chmod +x run_tests.sh
./run_tests.sh
```

## Test Utilities

The `tests/utils.py` module provides helper functions:

- **`TestResult`**: Container class for structured test results
- **`format_assertion_error()`**: Formats error messages consistently
- **`validate_query_result()`**: Validates query results
- **`get_test_summary()`**: Generates test execution summary

Example usage:
```python
from tests.utils import format_assertion_error, TestResult

# Format error message
error_msg = format_assertion_error(dupes, "Duplicate IDs")
assert not dupes, error_msg

# Create test result
result = TestResult(
    test_name="test_example",
    passed=True,
    duration=0.5,
    data={"records_checked": 100}
)
```

## Contributing

When adding new tests:

1. **Add appropriate pytest markers** - Categorize your test
2. **Use existing fixtures** - Leverage `mysql_conn` and other fixtures
3. **Follow naming convention** - `test_<table>_<validation_type>`
4. **Include descriptive docstrings** - Document what the test validates
5. **Add to appropriate section** - Place in the correct category section
6. **Test your test** - Verify it works before committing

Example new test:
```python
@pytest.mark.primary_key
def test_newtable_id_is_unique(mysql_conn):
    """Ensure ID is unique in newTable table."""
    sql = """
        SELECT ID, COUNT(*) AS cnt
        FROM newTable
        GROUP BY ID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate IDs found: {dupes}"
```

## Test Statistics

Current test suite includes:
- **Total Tests**: 34
- **Primary Key Tests**: 8
- **Foreign Key Tests**: 9
- **Business Rule Tests**: 5
- **Data Quality Tests**: 4
- **Relationship Tests**: 2
- **Circular Reference Tests**: 1
- **Bit Field Tests**: 3
- **Date/Time Tests**: 2
- **Smoke Tests**: 2 (critical path)

## CI/CD Integration

### Jenkins

The framework includes a complete Jenkins pipeline (`Jenkinsfile`) that:
- Sets up Python environment
- Validates database connectivity
- Runs tests in parallel by category
- Generates HTML and JUnit XML reports
- Sends email notifications

### GitHub Actions (Optional)

You can also use GitHub Actions. Example workflow:

```yaml
name: Database Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        env:
          MYSQL_HOST: ${{ secrets.MYSQL_HOST }}
          MYSQL_USER: ${{ secrets.MYSQL_USER }}
          MYSQL_PASSWORD: ${{ secrets.MYSQL_PASSWORD }}
          MYSQL_DATABASE: ${{ secrets.MYSQL_DATABASE }}
        run: |
          pytest --html=report.html --self-contained-html
      - name: Upload report
        uses: actions/upload-artifact@v2
        with:
          name: test-report
          path: report.html
```

## Performance Tips

1. **Use session-scoped fixtures** - Database connection is reused (already implemented)
2. **Run tests in parallel** - Use `pytest -n auto` for faster execution
3. **Run specific markers** - Use `-m` flag to run only relevant tests
4. **Use smoke tests** - Run `-m smoke` for quick validation

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review test execution logs
3. Check pytest documentation: https://docs.pytest.org/
4. Review Jenkins pipeline logs for CI/CD issues

## License

[Your License Here]
