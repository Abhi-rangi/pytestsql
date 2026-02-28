"""
Test utilities and helper functions for standardized testing framework.
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class TestResult:
    """Container for test result data."""
    
    def __init__(self, test_name: str, passed: bool, message: str = "", 
                 duration: float = 0.0, data: Optional[Dict] = None):
        self.test_name = test_name
        self.passed = passed
        self.message = message
        self.duration = duration
        self.timestamp = datetime.now().isoformat()
        self.data = data or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert test result to dictionary."""
        return {
            "test_name": self.test_name,
            "passed": self.passed,
            "message": self.message,
            "duration": self.duration,
            "timestamp": self.timestamp,
            "data": self.data
        }


def format_assertion_error(dupes_or_invalid: List[Dict], error_type: str) -> str:
    """
    Format assertion error messages consistently.
    
    Args:
        dupes_or_invalid: List of dictionaries containing error data
        error_type: Type of error (e.g., "Duplicate IDs", "Invalid references")
    
    Returns:
        Formatted error message string
    """
    if not dupes_or_invalid:
        return ""
    
    count = len(dupes_or_invalid)
    error_msg = f"{error_type} found ({count} record(s)):\n"
    
    # Limit display to first 10 records to avoid overwhelming output
    display_count = min(10, count)
    for i, record in enumerate(dupes_or_invalid[:display_count], 1):
        error_msg += f"  {i}. {record}\n"
    
    if count > display_count:
        error_msg += f"  ... and {count - display_count} more record(s)\n"
    
    return error_msg


def validate_query_result(result: List[Dict], expected_empty: bool = True, 
                         error_message: str = "") -> bool:
    """
    Validate query results and return boolean.
    
    Args:
        result: Query result list
        expected_empty: Whether result should be empty (True) or not empty (False)
        error_message: Custom error message
    
    Returns:
        True if validation passes, False otherwise
    """
    is_empty = len(result) == 0
    
    if expected_empty:
        return is_empty
    else:
        return not is_empty


def get_test_summary(results: List[TestResult]) -> Dict[str, Any]:
    """
    Generate test execution summary.
    
    Args:
        results: List of TestResult objects
    
    Returns:
        Summary dictionary with statistics
    """
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed
    total_duration = sum(r.duration for r in results)
    
    return {
        "total_tests": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": (passed / total * 100) if total > 0 else 0,
        "total_duration": total_duration,
        "average_duration": total_duration / total if total > 0 else 0
    }
