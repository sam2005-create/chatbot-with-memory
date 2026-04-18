from database import create_table, insert_chat
from chatbot import generate_response

def main():
    # setup database
    create_table()

    print("Chatbot with Memory (type 'exit' to quit)\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        # generate response
        response = generate_response(user_input)

        # print response
        print("Bot:", response)

        # store in database
        insert_chat(user_input, response)


if __name__ == "__main__":
    main()