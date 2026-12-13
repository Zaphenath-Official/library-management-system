
import asyncio
from decimal import Decimal

from features.core_library.fines import service
from features.core_library.fines.models import FineReason


async def test_fines():
    print("\n TESTING MOCK FINES - test_mock_fines.py:10")

    # Test fine creation
    fine = await service.create_fine(
        None, 1, 1, Decimal("50.00"), FineReason.OVERDUE
    )
    print("1. Fine created: - test_mock_fines.py:16", fine["id"])

    # Test retrieval
    retrieved = await service.get_fine(None, fine["id"])
    print("2. Fine retrieved: - test_mock_fines.py:20", retrieved["id"])

    # Test unpaid fine check
    unpaid = await service.has_unpaid_fines(None, 1)
    print("3. Member has unpaid fine: - test_mock_fines.py:24", unpaid)

    # Test payment
    paid = await service.pay_fine(
        None, fine["id"], "TEST123"
    )
    print("4. Fine payment status: - test_mock_fines.py:30", paid["status"])

    # Test unpaid check after payment
    unpaid_after = await service.has_unpaid_fines(None, 1)
    print("5. Unpaid after payment: - test_mock_fines.py:34", unpaid_after)

    # Test duplicate prevention
    duplicate = await service.create_fine(
        None, 1, 1, Decimal("50.00"), FineReason.OVERDUE
    )
    print("6. Duplicate prevented: - test_mock_fines.py:40", duplicate["id"] == fine["id"])


if __name__ == "__main__":
    asyncio.run(test_fines())
