from app.generation.answerability_checker import check_answerability

# Test 1: Direct evidence exists.
earned_leave_chunks = [
    {
        "content": (
            "Earned Leave may be carried over to subsequent "
            "Leave Years up to a maximum of sixty (60) days. "
            "The earned leave can be adjusted with the notice "
            "period but it is not cashable."
        ),
        "filename": "HR_Handbook.pdf",
        "page_number": 41,
    }
]


# Test 2: Related topic, but insufficient evidence.
birthday_chunks = [
    {
        "content": (
            "Each employee will also be entitled to any two "
            "(2) holidays to be chosen by him/her out of the "
            "list of Restricted Holidays."
        ),
        "filename": "HR_Handbook.pdf",
        "page_number": 42,
    }
]


def run_tests():

    print("\nTEST 1: Earned Leave")

    result1 = check_answerability(
        query="How many days of earned leave can be carried forward?",
        chunks=earned_leave_chunks,
    )

    print(result1)

    print("\nTEST 2: Birthday Holidays")

    result2 = check_answerability(
        query="How many paid holidays are provided specifically for employees' birthdays?",
        chunks=birthday_chunks,
    )

    print(result2)


if __name__ == "__main__":
    run_tests()
