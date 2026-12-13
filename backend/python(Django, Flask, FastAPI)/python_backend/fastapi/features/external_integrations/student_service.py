MOCK_STUDENT_REGISTRY = {
    "CS/0001/2022": True,
    "CS/0002/2022": True,
    "CS/0003/2022": False,
}


async def verify_student_enrollment(reg_no: str):
    if reg_no not in MOCK_STUDENT_REGISTRY:
        return None

    return {
        "regNo": reg_no,
        "enrolled": MOCK_STUDENT_REGISTRY[reg_no],
    }