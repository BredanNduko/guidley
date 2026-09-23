from services.embeddings import create_embedding
from services.llm import generate_answer
from services.vector_store import vector_store


TEST_QUERIES = [
    {
        "question": "How many annual leave days do employees receive?",
        "expected_phrase": "21 days",
    },
    {
        "question": "Who handles payroll questions?",
        "expected_phrase": "HR",
    },
    {
        "question": "What happens during onboarding?",
        "expected_phrase": "account setup",
    },
    {
        "question": "How should remote employees communicate?",
        "expected_phrase": "communication tools",
    },
    {
        "question": "How should suspicious emails be reported?",
        "expected_phrase": "IT support",
    },
]


def evaluate():
    correct = 0

    for item in TEST_QUERIES:
        embedding = create_embedding(item["question"])

        results = vector_store.search(
            embedding,
            top_k=3,
        )

        answer = generate_answer(
            item["question"],
            results,
        )

        found = (
            item["expected_phrase"].lower()
            in answer.lower()
        )

        if found:
            correct += 1

        print(f"\nQuestion: {item['question']}")
        print(f"Expected phrase: {item['expected_phrase']}")
        print(f"Answer: {answer}")
        print(f"Result: {'PASS' if found else 'FAIL'}")

    total = len(TEST_QUERIES)
    percentage = (correct / total) * 100

    print("\nAnswer Evaluation")
    print("-----------------")
    print(f"Correct: {correct}/{total}")
    print(f"Reference coverage: {percentage:.2f}%")


if __name__ == "__main__":
    evaluate()