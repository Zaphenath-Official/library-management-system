"""
BACKGROUND OPERATIONS FEATURE INTERFACE

EXPOSES:
Background and logging operations.

REQUIRES:
Loan and member identifiers from Core Library.
"""

BACKGROUND_OPS_EXPOSES = {
    "log_loan_return": ["loan_id", "member_id"],
}

BACKGROUND_OPS_REQUIRES = {
    "CoreLibrary": [
        "loan_id",
        "member_id",
    ],
}