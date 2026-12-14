
from uuid import uuid4

from app.utils.agent_runner import run_sql_agent
from dotenv import load_dotenv
import re
load_dotenv()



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

            print("\n==================== SQL generated ========================\n")
            print("\n",result["generated_sql_query"])

            print("\nAssistant:")
            print(result["final_answer"])

        except KeyboardInterrupt:
            print("\n\nChatbot: Goodbye!")
            break

        except Exception as error:
            message = str(error)

            if "rate_limit_exceeded" in message:
                wait = re.search(
                    r"try again in (\d+(?:\.\d+)?[a-z]+(?:\d+(?:\.\d+)?[a-z]+)*)",
                    message,
                )
                print(
                    "\nThe LLM rate limit was reached"
                    + (f". Try again in {wait.group(1)}." if wait else ".")
                    + " You can also switch models by changing LLM_NAME in .env."
                )
            else:
                print(f"\nError: {error}")

if __name__ == "__main__":
    main()
