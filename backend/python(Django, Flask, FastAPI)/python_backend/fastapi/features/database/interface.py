"""
DATABASE FEATURE INTERFACE

EXPOSES:
Database connection, session management and table initialization.

REQUIRES:
Application configuration and SQLAlchemy models.
"""

DATABASE_EXPOSES = {
    "get_db": [],
    "create_tables": [],
    "check_database_connection": [],
}

DATABASE_REQUIRES = {
    "CoreLibrary": [
        "SQLAlchemy models",
    ],
    "Configuration": [
        "DATABASE_URL",
        "DEBUG",
    ],
}