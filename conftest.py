"""
Pytest fixtures for MySQL-backed tests (PDE).
Enhanced fixtures for standardized testing framework.
"""
import pytest
import logging
import sys
from datetime import datetime
from typing import Generator

from db_extract import get_connection


# Configure logging for tests
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('test_execution.log')
    ]
)
logger = logging.getLogger(__name__)


@pytest.fixture(scope="session")
def mysql_conn():
    """
    Session-scoped MySQL connection for all tests.
    Creates a single connection that is reused across all tests in the session.
    """
    logger.info("Creating MySQL session connection...")
    try:
        conn = get_connection()
        logger.info("MySQL connection established successfully")
        yield conn
    except Exception as e:
        logger.error(f"Failed to create MySQL connection: {e}")
        raise
    finally:
        if conn:
            conn.close()
            logger.info("MySQL session connection closed")


@pytest.fixture
def mysql_cursor(mysql_conn):
    """
    Per-test cursor (uses same session connection).
    Automatically closes cursor after each test.
    """
    with mysql_conn.cursor() as cur:
        yield cur


@pytest.fixture(scope="function")
def test_start_time():
    """Capture test start time for performance tracking."""
    return datetime.now()


@pytest.fixture(scope="function", autouse=True)
def test_logger(request, test_start_time):
    """
    Auto-use fixture that logs test execution.
    Logs test start, end, and duration.
    """
    test_name = request.node.name
    logger.info(f"Starting test: {test_name}")
    
    yield
    
    duration = (datetime.now() - test_start_time).total_seconds()
    # Check test result if available
    if hasattr(request.node, 'rep_call'):
        if request.node.rep_call.passed:
            logger.info(f"Test passed: {test_name} (Duration: {duration:.2f}s)")
        elif request.node.rep_call.failed:
            logger.error(f"Test failed: {test_name} (Duration: {duration:.2f}s)")
        elif request.node.rep_call.skipped:
            logger.warning(f"Test skipped: {test_name}")
    else:
        logger.info(f"Test completed: {test_name} (Duration: {duration:.2f}s)")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook to capture test results for logging.
    Stores test result in item.rep_call for use in fixtures.
    """
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture(scope="session")
def db_info(mysql_conn):
    """
    Database information fixture.
    Returns database metadata for test reporting.
    """
    from db_extract import execute_scalar
    
    db_name = execute_scalar(mysql_conn, "SELECT DATABASE()")
    db_version = execute_scalar(mysql_conn, "SELECT VERSION()")
    
    info = {
        "database": db_name,
        "version": db_version,
        "connection_time": datetime.now().isoformat()
    }
    
    logger.info(f"Database Info: {info}")
    return info


@pytest.fixture(scope="function")
def clean_test_data(mysql_conn):
    """
    Fixture for tests that need clean data.
    Can be extended to rollback transactions or clean test data.
    """
    # Start a transaction for rollback capability
    mysql_conn.begin()
    yield
    # Rollback any changes made during test
    mysql_conn.rollback()
