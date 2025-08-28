from transformers import pipeline

# Load the NER pipeline
ner = pipeline("ner", model="dslim/bert-base-NER", aggregation_strategy="simple")

def run_ner():
    text = input("\nEnter a sentence for Named Entity Recognition (NER):\n")

    result = ner(text)

    print("\n Named Entities Found:\n")
    for entity in result:
        print(f"{entity['word']} --> {entity['entity_group']} (score: {round(entity['score'], 2)})")

def main():
    while True:
        print("\n--- Hugging Face NER Menu ---")
        print("1. Named Entity Recognition")
        print("2. Exit")
        
        choice = input("Enter choice: ").strip()
        
        if choice == "1":
            run_ner()
        elif choice == "2":
            print("Exiting...")
            break
        else:
            print("Invalid choice! Try again.")

if __name__ == "__main__":
    main()



