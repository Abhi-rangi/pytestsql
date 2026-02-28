"""
Test cases for SSMS database validation.
Tests data integrity, foreign key relationships, business rules, and constraints.
"""
import pytest
from datetime import datetime, date

from db_extract import execute_query, execute_scalar


# ============================================================================
# PRIMARY KEY UNIQUENESS TESTS
# ============================================================================

@pytest.mark.primary_key
@pytest.mark.smoke
def test_user_userid_is_unique(mysql_conn):
    """Ensure UserID is unique in user table."""
    sql = """
        SELECT UserID, COUNT(*) AS cnt
        FROM user
        GROUP BY UserID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate UserIDs found: {dupes}"


@pytest.mark.primary_key
def test_enrollmentstatus_enrollmentstatusid_is_unique(mysql_conn):
    """Ensure EnrollmentStatusID is unique in enrollmentStatus table."""
    sql = """
        SELECT EnrollmentStatusID, COUNT(*) AS cnt
        FROM enrollmentStatus
        GROUP BY EnrollmentStatusID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate EnrollmentStatusIDs found: {dupes}"


@pytest.mark.primary_key
def test_virtualschool_virtualschoolid_is_unique(mysql_conn):
    """Ensure VirtualSchoolID is unique in virtualSchool table."""
    sql = """
        SELECT VirtualSchoolID, COUNT(*) AS cnt
        FROM virtualSchool
        GROUP BY VirtualSchoolID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate VirtualSchoolIDs found: {dupes}"


@pytest.mark.primary_key
def test_physicalschool_physicalschoolid_is_unique(mysql_conn):
    """Ensure PhysicalSchoolID is unique in physicalSchool table."""
    sql = """
        SELECT PhysicalSchoolID, COUNT(*) AS cnt
        FROM physicalSchool
        GROUP BY PhysicalSchoolID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate PhysicalSchoolIDs found: {dupes}"


@pytest.mark.primary_key
def test_fiscalyear_fiscalyearid_is_unique(mysql_conn):
    """Ensure FiscalYearID is unique in fiscalYear table."""
    sql = """
        SELECT FiscalYearID, COUNT(*) AS cnt
        FROM fiscalYear
        GROUP BY FiscalYearID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate FiscalYearIDs found: {dupes}"


@pytest.mark.primary_key
def test_enrollment_enrollmentid_is_unique(mysql_conn):
    """Ensure EnrollmentID is unique in enrollment table."""
    sql = """
        SELECT EnrollmentID, COUNT(*) AS cnt
        FROM enrollment
        GROUP BY EnrollmentID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate EnrollmentIDs found: {dupes}"


@pytest.mark.primary_key
def test_enrollmentstatuslog_enrollmentstatuslogid_is_unique(mysql_conn):
    """Ensure EnrollmentStatusLogID is unique in enrollmentStatusLog table."""
    sql = """
        SELECT EnrollmentStatusLogID, COUNT(*) AS cnt
        FROM enrollmentStatusLog
        GROUP BY EnrollmentStatusLogID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate EnrollmentStatusLogIDs found: {dupes}"


@pytest.mark.primary_key
def test_student_studentid_is_unique(mysql_conn):
    """Ensure StudentID is unique in student table."""
    sql = """
        SELECT StudentID, COUNT(*) AS cnt
        FROM student
        GROUP BY StudentID
        HAVING COUNT(*) > 1
    """
    dupes = execute_query(mysql_conn, sql)
    assert not dupes, f"Duplicate StudentIDs found: {dupes}"


# ============================================================================
# FOREIGN KEY INTEGRITY TESTS
# ============================================================================

@pytest.mark.foreign_key
@pytest.mark.smoke
def test_enrollment_userid_references_user(mysql_conn):
    """Ensure all UserIDs in enrollment exist in user table."""
    sql = """
        SELECT e.EnrollmentID, e.UserID
        FROM enrollment e
        LEFT JOIN user u ON e.UserID = u.UserID
        WHERE e.UserID IS NOT NULL AND u.UserID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"Enrollment records with invalid UserID: {orphaned}"


@pytest.mark.foreign_key
def test_enrollment_enrollmentstatusid_references_enrollmentstatus(mysql_conn):
    """Ensure all EnrollmentStatusIDs in enrollment exist in enrollmentStatus table."""
    sql = """
        SELECT e.EnrollmentID, e.EnrollmentStatusID
        FROM enrollment e
        LEFT JOIN enrollmentStatus es ON e.EnrollmentStatusID = es.EnrollmentStatusID
        WHERE e.EnrollmentStatusID IS NOT NULL AND es.EnrollmentStatusID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"Enrollment records with invalid EnrollmentStatusID: {orphaned}"


@pytest.mark.foreign_key
def test_enrollment_virtualschoolid_references_virtualschool(mysql_conn):
    """Ensure all VirtualSchoolIDs in enrollment exist in virtualSchool table."""
    sql = """
        SELECT e.EnrollmentID, e.VirtualSchoolID
        FROM enrollment e
        LEFT JOIN virtualSchool vs ON e.VirtualSchoolID = vs.VirtualSchoolID
        WHERE e.VirtualSchoolID IS NOT NULL AND vs.VirtualSchoolID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"Enrollment records with invalid VirtualSchoolID: {orphaned}"


@pytest.mark.foreign_key
def test_enrollment_physicalschoolid_references_physicalschool(mysql_conn):
    """Ensure all PhysicalSchoolIDs in enrollment exist in physicalSchool table."""
    sql = """
        SELECT e.EnrollmentID, e.PhysicalSchoolID
        FROM enrollment e
        LEFT JOIN physicalSchool ps ON e.PhysicalSchoolID = ps.PhysicalSchoolID
        WHERE e.PhysicalSchoolID IS NOT NULL AND ps.PhysicalSchoolID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"Enrollment records with invalid PhysicalSchoolID: {orphaned}"


@pytest.mark.foreign_key
def test_enrollment_enrollmentstatuslogid_references_enrollmentstatuslog(mysql_conn):
    """Ensure all EnrollmentStatusLogIDs in enrollment exist in enrollmentStatusLog table."""
    sql = """
        SELECT e.EnrollmentID, e.EnrollmentStatusLogID
        FROM enrollment e
        LEFT JOIN enrollmentStatusLog esl ON e.EnrollmentStatusLogID = esl.EnrollmentStatusLogID
        WHERE e.EnrollmentStatusLogID IS NOT NULL AND esl.EnrollmentStatusLogID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"Enrollment records with invalid EnrollmentStatusLogID: {orphaned}"


@pytest.mark.foreign_key
def test_enrollmentstatuslog_enrollmentid_references_enrollment(mysql_conn):
    """Ensure all EnrollmentIDs in enrollmentStatusLog exist in enrollment table."""
    sql = """
        SELECT esl.EnrollmentStatusLogID, esl.EnrollmentID
        FROM enrollmentStatusLog esl
        LEFT JOIN enrollment e ON esl.EnrollmentID = e.EnrollmentID
        WHERE esl.EnrollmentID IS NOT NULL AND e.EnrollmentID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"EnrollmentStatusLog records with invalid EnrollmentID: {orphaned}"


@pytest.mark.foreign_key
def test_enrollmentstatuslog_enrollmentstatusid_references_enrollmentstatus(mysql_conn):
    """Ensure all EnrollmentStatusIDs in enrollmentStatusLog exist in enrollmentStatus table."""
    sql = """
        SELECT esl.EnrollmentStatusLogID, esl.EnrollmentStatusID
        FROM enrollmentStatusLog esl
        LEFT JOIN enrollmentStatus es ON esl.EnrollmentStatusID = es.EnrollmentStatusID
        WHERE esl.EnrollmentStatusID IS NOT NULL AND es.EnrollmentStatusID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"EnrollmentStatusLog records with invalid EnrollmentStatusID: {orphaned}"


@pytest.mark.foreign_key
def test_student_userid_references_user(mysql_conn):
    """Ensure all UserIDs in student exist in user table."""
    sql = """
        SELECT s.StudentID, s.UserID
        FROM student s
        LEFT JOIN user u ON s.UserID = u.UserID
        WHERE s.UserID IS NOT NULL AND u.UserID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"Student records with invalid UserID: {orphaned}"


@pytest.mark.foreign_key
def test_student_enrollmentid_references_enrollment(mysql_conn):
    """Ensure all EnrollmentIDs in student exist in enrollment table."""
    sql = """
        SELECT s.StudentID, s.EnrollmentID
        FROM student s
        LEFT JOIN enrollment e ON s.EnrollmentID = e.EnrollmentID
        WHERE s.EnrollmentID IS NOT NULL AND e.EnrollmentID IS NULL
    """
    orphaned = execute_query(mysql_conn, sql)
    assert not orphaned, f"Student records with invalid EnrollmentID: {orphaned}"


# ============================================================================
# BUSINESS RULE VALIDATION TESTS
# ============================================================================

@pytest.mark.business_rule
def test_user_dateofbirth_not_in_future(mysql_conn):
    """Ensure DateOfBirth is not in the future."""
    sql = """
        SELECT UserID, DateOfBirth
        FROM user
        WHERE DateOfBirth IS NOT NULL AND DateOfBirth > CURDATE()
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Users with future DateOfBirth: {invalid}"


@pytest.mark.business_rule
def test_fiscalyear_enddate_after_begindate(mysql_conn):
    """Ensure EndDate is after BeginDate for fiscalYear records."""
    sql = """
        SELECT FiscalYearID, FiscalYearName, BeginDate, EndDate
        FROM fiscalYear
        WHERE BeginDate IS NOT NULL 
          AND EndDate IS NOT NULL 
          AND EndDate < BeginDate
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"FiscalYear records with EndDate before BeginDate: {invalid}"


@pytest.mark.business_rule
def test_physicalschool_type_in_allowed_values(mysql_conn):
    """Ensure PhysicalSchoolType is one of the allowed ENUM values."""
    allowed_types = {'Home School', 'Charter School', 'Public School', 'Private School'}
    sql = "SELECT PhysicalSchoolID, PhysicalSchoolType FROM physicalSchool WHERE PhysicalSchoolType IS NOT NULL"
    rows = execute_query(mysql_conn, sql)
    
    invalid = [r for r in rows if r["PhysicalSchoolType"] not in allowed_types]
    assert not invalid, f"PhysicalSchool records with invalid PhysicalSchoolType: {invalid}"


@pytest.mark.business_rule
def test_stateabbreviation_format(mysql_conn):
    """Ensure StateAbbreviation is 2 characters or NULL (if present)."""
    sql = """
        SELECT VirtualSchoolID, StateAbbreviation
        FROM virtualSchool
        WHERE StateAbbreviation IS NOT NULL 
          AND LENGTH(StateAbbreviation) != 2
        UNION ALL
        SELECT PhysicalSchoolID, StateAbbreviation
        FROM physicalSchool
        WHERE StateAbbreviation IS NOT NULL 
          AND LENGTH(StateAbbreviation) != 2
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Records with invalid StateAbbreviation format (should be 2 chars): {invalid}"


@pytest.mark.business_rule
@pytest.mark.data_quality
def test_email_format_basic(mysql_conn):
    """Basic email format validation (contains @ and .)."""
    sql = """
        SELECT UserID, EmailAddress
        FROM user
        WHERE EmailAddress IS NOT NULL 
          AND (EmailAddress NOT LIKE '%%@%%' OR EmailAddress NOT LIKE '%%.%%')
        UNION ALL
        SELECT VirtualSchoolID, Email
        FROM virtualSchool
        WHERE Email IS NOT NULL 
          AND (Email NOT LIKE '%%@%%' OR Email NOT LIKE '%%.%%')
        UNION ALL
        SELECT PhysicalSchoolID, Email
        FROM physicalSchool
        WHERE Email IS NOT NULL 
          AND (Email NOT LIKE '%%@%%' OR Email NOT LIKE '%%.%%')
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Records with invalid email format: {invalid}"


# ============================================================================
# DATA QUALITY TESTS
# ============================================================================

@pytest.mark.data_quality
def test_user_username_not_empty_when_not_null(mysql_conn):
    """Ensure Username is not empty string when not NULL."""
    sql = """
        SELECT UserID, Username
        FROM user
        WHERE Username IS NOT NULL AND TRIM(Username) = ''
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Users with empty Username: {invalid}"


@pytest.mark.data_quality
def test_user_email_not_empty_when_not_null(mysql_conn):
    """Ensure EmailAddress is not empty string when not NULL."""
    sql = """
        SELECT UserID, EmailAddress
        FROM user
        WHERE EmailAddress IS NOT NULL AND TRIM(EmailAddress) = ''
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Users with empty EmailAddress: {invalid}"


@pytest.mark.data_quality
def test_enrollmentstatus_description_not_empty_when_not_null(mysql_conn):
    """Ensure Description is not empty string when not NULL."""
    sql = """
        SELECT EnrollmentStatusID, Description
        FROM enrollmentStatus
        WHERE Description IS NOT NULL AND TRIM(Description) = ''
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"EnrollmentStatus records with empty Description: {invalid}"


@pytest.mark.data_quality
def test_school_description_not_empty_when_not_null(mysql_conn):
    """Ensure Description is not empty string when not NULL for school tables."""
    sql = """
        SELECT VirtualSchoolID AS SchoolID, Description, 'virtualSchool' AS TableName
        FROM virtualSchool
        WHERE Description IS NOT NULL AND TRIM(Description) = ''
        UNION ALL
        SELECT PhysicalSchoolID AS SchoolID, Description, 'physicalSchool' AS TableName
        FROM physicalSchool
        WHERE Description IS NOT NULL AND TRIM(Description) = ''
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"School records with empty Description: {invalid}"


# ============================================================================
# RELATIONSHIP INTEGRITY TESTS
# ============================================================================

@pytest.mark.relationship
def test_student_has_valid_user_enrollment_combination(mysql_conn):
    """Ensure Student's UserID and EnrollmentID reference the same user."""
    sql = """
        SELECT s.StudentID, s.UserID, s.EnrollmentID, e.UserID AS EnrollmentUserID
        FROM student s
        INNER JOIN enrollment e ON s.EnrollmentID = e.EnrollmentID
        WHERE s.UserID IS NOT NULL 
          AND e.UserID IS NOT NULL
          AND s.UserID != e.UserID
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Student records where UserID doesn't match Enrollment's UserID: {invalid}"


@pytest.mark.relationship
def test_enrollment_has_at_least_one_school(mysql_conn):
    """Ensure enrollment has at least one school (VirtualSchoolID or PhysicalSchoolID)."""
    sql = """
        SELECT EnrollmentID, UserID, VirtualSchoolID, PhysicalSchoolID
        FROM enrollment
        WHERE VirtualSchoolID IS NULL AND PhysicalSchoolID IS NULL
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Enrollment records without any school reference: {invalid}"


# ============================================================================
# CIRCULAR REFERENCE TESTS
# ============================================================================

@pytest.mark.circular_reference
def test_enrollment_enrollmentstatuslogid_matches_enrollment(mysql_conn):
    """Test that enrollment.EnrollmentStatusLogID references a log entry for the same enrollment."""
    sql = """
        SELECT e.EnrollmentID, e.EnrollmentStatusLogID, esl.EnrollmentID AS LogEnrollmentID
        FROM enrollment e
        INNER JOIN enrollmentStatusLog esl ON e.EnrollmentStatusLogID = esl.EnrollmentStatusLogID
        WHERE e.EnrollmentID != esl.EnrollmentID
    """
    # The EnrollmentStatusLogID in enrollment should reference a log entry
    # that belongs to the same enrollment (EnrollmentID should match)
    mismatched = execute_query(mysql_conn, sql)
    assert not mismatched, f"Enrollment records where EnrollmentStatusLogID references a log for a different enrollment: {mismatched}"


# ============================================================================
# BIT FIELD VALIDATION TESTS
# ============================================================================

@pytest.mark.bit_field
def test_user_activeuser_is_bit(mysql_conn):
    """Ensure ActiveUser is valid bit value (0, 1, or NULL)."""
    sql = """
        SELECT UserID, ActiveUser
        FROM user
        WHERE ActiveUser IS NOT NULL 
          AND ActiveUser NOT IN (0, 1)
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Users with invalid ActiveUser value (should be 0, 1, or NULL): {invalid}"


@pytest.mark.bit_field
def test_school_isactive_is_bit(mysql_conn):
    """Ensure isActive is valid bit value (0, 1, or NULL) for school tables."""
    sql = """
        SELECT VirtualSchoolID AS SchoolID, isActive, 'virtualSchool' AS TableName
        FROM virtualSchool
        WHERE isActive IS NOT NULL AND isActive NOT IN (0, 1)
        UNION ALL
        SELECT PhysicalSchoolID AS SchoolID, isActive, 'physicalSchool' AS TableName
        FROM physicalSchool
        WHERE isActive IS NOT NULL AND isActive NOT IN (0, 1)
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"School records with invalid isActive value (should be 0, 1, or NULL): {invalid}"


@pytest.mark.bit_field
def test_enrollmentstatuslog_isofficial_is_bit(mysql_conn):
    """Ensure isOfficial is valid bit value (0, 1, or NULL)."""
    sql = """
        SELECT EnrollmentStatusLogID, isOfficial
        FROM enrollmentStatusLog
        WHERE isOfficial IS NOT NULL AND isOfficial NOT IN (0, 1)
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"EnrollmentStatusLog records with invalid isOfficial value (should be 0, 1, or NULL): {invalid}"


# ============================================================================
# DATE/TIME VALIDATION TESTS
# ============================================================================

@pytest.mark.date_time
def test_enrollment_enrollmentstatusdate_is_valid_datetime(mysql_conn):
    """Ensure EnrollmentStatusDate is a valid datetime or NULL."""
    sql = """
        SELECT EnrollmentID, EnrollmentStatusDate
        FROM enrollment
        WHERE EnrollmentStatusDate IS NOT NULL
          AND EnrollmentStatusDate < '1900-01-01'
    """
    # Basic check - dates shouldn't be too far in the past
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"Enrollment records with invalid EnrollmentStatusDate: {invalid}"


@pytest.mark.date_time
def test_fiscalyear_dates_are_valid_datetime(mysql_conn):
    """Ensure BeginDate and EndDate are valid datetime values."""
    sql = """
        SELECT FiscalYearID, BeginDate, EndDate
        FROM fiscalYear
        WHERE (BeginDate IS NOT NULL AND BeginDate < '1900-01-01')
           OR (EndDate IS NOT NULL AND EndDate < '1900-01-01')
    """
    invalid = execute_query(mysql_conn, sql)
    assert not invalid, f"FiscalYear records with invalid dates: {invalid}"
