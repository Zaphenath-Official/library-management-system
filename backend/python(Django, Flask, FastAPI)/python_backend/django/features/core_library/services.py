
"""
Core Library - Service Registry

Provides a central place to connect and access
the Core Library feature services.
"""

from . import books
from . import categories
from . import authors
from . import members
from . import loans
from . import reservations
from . import fines


def configure_services(database_repository, payment_service=None):
    """
    Configure the database and payment connections
    for all Core Library services.
    """

    books.set_repository(database_repository)
    categories.set_repository(database_repository)
    authors.set_repository(database_repository)
    members.set_repository(database_repository)
    loans.set_repository(database_repository)
    reservations.set_repository(database_repository)
    fines.set_repository(database_repository)

    if payment_service is not None:
        fines.set_payment_service(payment_service)


def get_services():
    """Return all Core Library service modules."""

    return {
        "books": books,
        "categories": categories,
        "authors": authors,
        "members": members,
        "loans": loans,
        "reservations": reservations,
        "fines": fines,
    }
