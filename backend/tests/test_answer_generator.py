from app.generation.answer_generator import generate_answer

query = "How many days of earned leave can be carried forward?"

chunks = [
    {
        "content": (
            "Earned Leave may be carried over to subsequent "
            "Leave Years up to a maximum of sixty (60) days. "
            "The earned leave can be adjusted with the notice "
            "period but it is not cashable."
        ),
        "filename": "HR_Handbook.pdf",
        "page_number": 41,
    },
    {
        "content": ("Sick Leave may be availed as half day leave."),
        "filename": "HR_Handbook.pdf",
        "page_number": 40,
    },
]

result = generate_answer(
    query=query,
    chunks=chunks,
)

print("\nGenerated Answer:")
print(result["answer"])

print("\nSources:")

for source in result["sources"]:
    print(source)
