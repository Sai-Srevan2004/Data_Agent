
from uuid import uuid4

from app.utils.agent_runner import run_sql_agent


def main():
    thread_id = str(uuid4())

    print("\n" + "=" * 55)
    print("                 AI SQL CHATBOT")
    print("=" * 55)
    print("Ask questions about your database.")
    print("Type 'exit' or 'quit' to end the conversation.")
    print("-" * 55)

    while True:
        try:
            user_question = input("\nYou: ").strip()

            if not user_question:
                continue

            if user_question.lower() in {"exit", "quit"}:
                print("\nChatbot: Goodbye!")
                break

            result = run_sql_agent(
                user_question=user_question,
                thread_id=thread_id,
            )

            print("\nAssistant:")
            print(result["final_answer"])

        except KeyboardInterrupt:
            print("\n\nChatbot: Goodbye!")
            break

        except Exception as error:
            print(f"\nError: {error}")


if __name__ == "__main__":
    main()
