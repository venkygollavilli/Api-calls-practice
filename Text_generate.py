from transformers import pipeline

generator = pipeline("text-generation", model="microsoft/DialoGPT-small")

def mini_chatbot():
    print(" DistilGPT-2 Chatbot (type 'quit' to exit)\n")
    

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "quit":
            print("Chatbot: Goodbye! ")
            break

        # Build prompt with role tags
        prompt =f"User: {user_input}\nChatbot:"

        # Generate
        result = generator(
            prompt,
            max_new_tokens=80,
            temperature=0.7,
            top_p=0.9,
            
        )

        # Extract chatbot answer
        text = result[0]["generated_text"]
        answer = text.split("Chatbot:")[-1].split("User:")[0].strip()

        print("Chatbot:", answer)

        

if __name__ == "__main__":
    mini_chatbot()
