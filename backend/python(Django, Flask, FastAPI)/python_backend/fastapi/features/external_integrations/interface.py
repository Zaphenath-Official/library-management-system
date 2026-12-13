"""
EXTERNAL INTEGRATIONS FEATURE INTERFACE

EXPOSES:
- lookupBookByIsbn
- verifyStudentEnrollment

REQUIRES:
- Mock ISBN provider
- Mock student registry

NOTES:
- ISBN lookups use temporary mock data.
- Student enrollment checks use temporary mock data.
- No live external services are contacted.
"""

EXTERNAL_INTEGRATIONS_EXPOSES = [
    "lookupBookByIsbn",
    "verifyStudentEnrollment",
]

EXTERNAL_INTEGRATIONS_REQUIRES = [
    "lookup_book_by_isbn",
    "verify_student_enrollment",
]