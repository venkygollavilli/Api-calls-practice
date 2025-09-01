
from transformers import pipeline

# Initialize pipelines
text_gen = pipeline("text-generation", model="gpt2")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
sentiment = pipeline("sentiment-analysis")

def run_text_generation():
    prompt = input("\nEnter a prompt for text generation:\n")
    
    try:
        temperature = float(input("Set temperature (0.1 - 1.0, default=0.7): ") or 0.7)
        max_tokens = int(input("Set max_new_tokens (default=50): ") or 50)
        top_p = float(input("Set top_p (0.1 - 1.0, default=0.9): ") or 0.9)
    except ValueError:
        print(" Invalid input, using defaults.")
        temperature, max_tokens, top_p = 0.7, 50, 0.9

    result = text_gen(
        prompt, 
        max_new_tokens=max_tokens, 
        temperature=temperature, 
        top_p=top_p
    )
    print("\n Generated Text:\n", result[0]["generated_text"])

def run_summarization():
    text = input("\nEnter text to summarize:\n")

    try:
        max_length = int(input("Set max_length for summary (default=60): ") or 60)
        min_length = int(input("Set min_length for summary (default=20): ") or 20)
        temperature = float(input("Set temperature (0.1 - 1.0, default=0.7): ") or 0.7)
        top_p = float(input("Set top_p (0.1 - 1.0, default=0.9): ") or 0.9)
    except ValueError:
        print(" Invalid input, using defaults.")
        max_length, min_length, temperature, top_p = 60, 20, 0.7, 0.9

    result = summarizer(
        text, 
        max_length=max_length, 
        min_length=min_length, 
        do_sample=True,  # enable sampling
        temperature=temperature,
        top_p=top_p
    )
    print("\n Summary:\n", result[0]["summary_text"])

def run_sentiment_analysis():
    text = input("\nEnter text for sentiment analysis:\n")
    result = sentiment(text)
    print("\n Sentiment:\n", result[0]["label"], " (score:", round(result[0]["score"], 2), ")")

def main():
    while True:
        print("\n--- Hugging Face NLP Menu ---")
        print("1. Text Generation")
        print("2. Summarization")
        print("3. Sentiment Analysis")
        print("4. Exit")
        
        choice = input("Enter choice: ").strip()
        
        if choice == "1":
            run_text_generation()
        elif choice == "2":
            run_summarization()
        elif choice == "3":
            run_sentiment_analysis()
        elif choice == "4":
            print("Exiting... ")
            break
        else:
            print("Invalid choice! Try again.")

if __name__ == "__main__":
    main()
    
