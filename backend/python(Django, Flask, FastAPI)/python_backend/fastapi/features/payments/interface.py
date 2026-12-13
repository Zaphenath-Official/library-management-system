
"""
PAYMENTS FEATURE INTERFACE

EXPOSES:
- initiateMpesaPayment

REQUIRES:
- Temporary mock repository
- Payment ID generation

NOTES:
- M-Pesa payment initiation is simulated.
- No live Safaricom API calls are made.
- No real financial transactions are processed.
"""

PAYMENTS_EXPOSES = [
    "initiateMpesaPayment",
]

PAYMENTS_REQUIRES = [
    "payments",
    "generate_id",
]
