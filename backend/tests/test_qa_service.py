from app.core.database import SessionLocal
from app.services.qa_service import answer_question


def test_policy_question():

    query = "How many days of earned leave can be carried forward?"

    with SessionLocal() as db:

        result = answer_question(
            db=db,
            query=query,
            source_filename="HR_Handbook.pdf",
        )

    print("\nGenerated Answer:")
    print(result["answer"])

    print("\nSources:")

    for source in result["sources"]:
        print(source)


if __name__ == "__main__":
    test_policy_question()
