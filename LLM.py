from transformers import pipeline

# Choose 2–3 models for comparison
MODELS = {
    "GPT-2": "gpt2",
    "DistilGPT-2": "distilgpt2",
    "BART (summarization)": "facebook/bart-large-cnn"
}

# Load pipelines (text-generation for GPTs, summarization for BART)
pipelines = {
    "GPT-2": pipeline("text-generation", model=MODELS["GPT-2"]),
    "DistilGPT-2": pipeline("text-generation", model=MODELS["DistilGPT-2"]),
    "BART (summarization)": pipeline("summarization", model=MODELS["BART (summarization)"])
}

def compare_models(prompt: str):
    print(f"\n Prompt: {prompt}\n")
    for name, pipe in pipelines.items():
        print(f"--- {name} ---")
        if "summarization" in pipe.task:  
            # Summarization models need longer input
            text = prompt + " This is a long detailed explanation of why this topic matters in today's world. " * 3
            result = pipe(text, max_length=50, min_length=20, do_sample=False)
            print(result[0]["summary_text"])
        else:
            result = pipe(prompt, max_new_tokens=50, temperature=0.7, top_p=0.9)
            print(result[0]["generated_text"])
        print()

def main():
    print(" Hugging Face Model Comparison\n"
          "Enter a prompt (blank to quit). Example:\n"
          "  'Explain the importance of AI in healthcare.'\n")

    while True:
        prompt = input("\nEnter your prompt: ").strip()
        if not prompt:
            break
        compare_models(prompt)

if __name__ == "__main__":
    main()
