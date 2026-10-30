from database import create_table, insert_chat
from chatbot import generate_response

QUIT_WORDS = ("exit", "quit", "bye")


def main():
    create_table()
    print("Chatbot with Memory (type 'exit' to quit)\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue

        if user_input.lower() in QUIT_WORDS:
            print("Bot: Goodbye!")
            break

        response = generate_response(user_input)
        print(f"Bot: {response}\n")

        # saved once here, so memory recall doesn't show duplicates
        insert_chat(user_input, response)


if __name__ == "__main__":
    main()
