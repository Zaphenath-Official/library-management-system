
import pytest
from decimal import Decimal

from features.core_library.fines import service
from features.core_library.fines.schemas import FineReason
from features.mock_data.repository import reset_repository


@pytest.mark.asyncio
async def test_fines():
    print("\nTESTING MOCK FINES - test_mock_fines.py:11")

    reset_repository()

    # Test fine creation
    fine = await service.create_fine(
        1, 1, Decimal("50.00"), FineReason.OVERDUE
    )
    print("1. Fine created: - test_mock_fines.py:19", fine["id"])

    # Test retrieval
    retrieved = await service.get_fine(fine["id"])
    print("2. Fine retrieved: - test_mock_fines.py:23", retrieved["id"])

    # Test unpaid fine check
    unpaid = await service.has_unpaid_fines(1)
    print("3. Member has unpaid fine: - test_mock_fines.py:27", unpaid)

    # Test payment
    paid = await service.pay_fine(fine["id"], "TEST123")
    print("4. Fine payment status: - test_mock_fines.py:31", paid["status"])

    # Test unpaid check after payment
    unpaid_after = await service.has_unpaid_fines(1)
    print("5. Unpaid after payment: - test_mock_fines.py:35", unpaid_after)

    # Test duplicate prevention
    duplicate = await service.create_fine(
        1, 1, Decimal("50.00"), FineReason.OVERDUE
    )
    print("6. Duplicate prevented: - test_mock_fines.py:41", duplicate["id"] == fine["id"])


if __name__ == "__main__":
    asyncio.run(test_fines())
