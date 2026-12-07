# ==========================================
# CORE LIBRARY DOMAIN - INTERFACE
# Architecture 3
# =========================================

# ==========================================
# BOOKS
# ==========================================

def list_books(q=None, category_id=None, page=None,
               limit=None, sort=None):
    """List or search books with filtering and pagination."""
    ...

def create_book(data):
    """Create a new book."""
    ...

def get_book(book_id):
    """Retrieve a single book."""
    ...

def replace_book(book_id, data):
    """Completely replace an existing book."""
    ...

def update_book(book_id, data):
    """Partially update an existing book."""
    ...

def delete_book(book_id):
    """Delete a book."""
    ...

# ==========================================
# CATEGORIES
# ==========================================

def list_categories():
    """List all book categories."""
    ...

def create_category(data, requesting_user):
    """Create a new book category."""
    ...

def get_category(category_id):
    """Retrieve a single category."""
    ...
    
# ==========================================
# AUTHORS
# ==========================================

def list_authors(page=None, limit=None):
    """List authors with pagination."""

    ...

def create_author(data, requesting_user):
    """Create a new author."""

    ...

def get_author(author_id):
    """Retrieve a single author."""

    ...
    

# ==========================================
# MEMBERS
# ==========================================

def list_members(page=None, limit=None):
    """List members with pagination. Librarians only."""
    ...

def register_member(data):
    """Register a new library member."""
    ...

def get_member(member_id, requesting_user):
    """Retrieve member details with ownership authorization."""
    ...

def update_member(member_id, data, requesting_user):
    """Update member details with authorization."""
    ...

def deactivate_member(member_id, requesting_user):
    """Deactivate a member. Librarians only."""
    ...




# ==========================================
# LOANS
# ==========================================

def list_loans(member_id=None, status=None,
               page=None, limit=None, requesting_user=None):
    """List loans with filters and pagination."""
    ...

def borrow_book(data, requesting_user):
    """Borrow an available book after checking eligibility."""
    ...

def get_loan(loan_id, requesting_user):
    """Retrieve a loan with ownership authorization."""
    ...

def return_loan(loan_id, requesting_user):
    """Return a borrowed book and close its loan."""
    ...

def renew_loan(loan_id, requesting_user):
    """Renew a loan after checking renewal eligibility."""
    ...




# ==========================================
# RESERVATIONS
# ==========================================

def list_reservations(page=None, limit=None,
                      requesting_user=None):
    """List reservations with pagination."""
    ...

def create_reservation(data, requesting_user):
    """Create a book reservation."""
    ...

def get_reservation(reservation_id, requesting_user):
    """Retrieve a reservation with authorization."""
    ...

def cancel_reservation(reservation_id, requesting_user):
    """Cancel an existing reservation."""
    ...

# ==========================================
# FINES
# ==========================================

def list_fines(status=None, page=None, limit=None,
               requesting_user=None):
    """List fines. Members can see only their own fines."""
    ...

def get_fine(fine_id, requesting_user):
    """Retrieve a fine with authorization."""
    ...

def calculate_fine(loan_id, requesting_user):
    """Calculate the fine for a loan."""
    ...

def pay_fine(fine_id, mpesa_receipt=None,
             requesting_user=None):
    """Mark a fine as paid using its payment receipt."""
    ...

# ==========================================
# EXPOSED FUNCTIONS
# Functions provided by Core Library to other features
# ==========================================
def get_book_availability(book_id):
    """Provide book availability information to other features."""
    ...


def get_member_details(member_id):
    """Provide member information to other features."""
    ...


def get_loan_details(loan_id):
    """Provide loan information to other features."""
    ...


def get_overdue_loans(as_of=None):
    """Provide overdue loan records to background jobs."""
    ...


def get_member_active_loans(member_id):
    """Provide a member's active loans to other features."""
    ...


def get_member_unpaid_fines(member_id):
    """Provide a member's unpaid fines to other features."""
    ...

# ==========================================
# REQUIRED FUNCTIONS
# Functions Core Library expects from other features
# ==========================================
# DATABASE TEAM

def save_record(entity, data):
    """Save a new database record."""
    ...


def get_record(entity, record_id):
    """Retrieve a database record."""
    ...


def list_records(entity, filters=None, page=None, limit=None):
    """Retrieve database records with filtering and pagination."""
    ...


def update_record(entity, record_id, data):
    """Update an existing database record."""
    ...


def delete_record(entity, record_id):
    """Delete a database record."""
    ...


# EXTERNAL INTEGRATIONS TEAM

def verify_student(reg_no):
    """Verify a student's registration number."""
    ...


# NOTIFICATIONS TEAM

def send_notification(member_id, notification_type, message, data=None):
    """Request a notification to be sent to a member."""
    ...


# PAYMENTS TEAM

def verify_fine_payment(fine_id, mpesa_receipt):
    """Verify a fine payment through the payment feature."""
    ...