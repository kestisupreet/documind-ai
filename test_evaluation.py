
from src.retriever import search_documents

WORKSPACE_ID = "my_documents"

test_cases = [
    {
        "question": "What technical skills are mentioned?",
        "expected_source": "Data-Engineer-Resume.pdf"
    },
    {
        "question": "What are SQL constraints?",
        "expected_source": "Data_Analyst_SQL_Theory_Interview_QA.pdf"
    },
    {
        "question": "Explain SQL joins.",
        "expected_source": "Data_Analyst_SQL_Theory_Interview_QA.pdf"
    },
    {
        "question": "What machine learning skills are mentioned?",
        "expected_source": "Data-Engineer-Resume.pdf"
    }
]

passed = 0

for index, test in enumerate(test_cases, start=1):

    print(f"\nTest {index}: {test['question']}")

    results = search_documents(
        test["question"],
        k=4,
        workspace_id=WORKSPACE_ID
    )

    retrieved_sources = [
        doc.metadata.get("source", "Unknown")
        for doc in results
    ]

    print("Expected:", test["expected_source"])
    print("Retrieved:", retrieved_sources)

    if test["expected_source"] in retrieved_sources:
        print("Result: PASS")
        passed += 1
    else:
        print("Result: FAIL")

accuracy = (passed / len(test_cases)) * 100

print("\n" + "=" * 40)
print(f"Retrieval Accuracy: {accuracy:.2f}%")
print(f"Passed: {passed}/{len(test_cases)}")
print("=" * 40)
