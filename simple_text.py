from transformers import pipeline

# Load text generation pipeline with distilgpt2 (lightweight GPT-2)
generator = pipeline("text-generation", model="distilgpt2")

# Give a prompt
prompt = "Once upon a time in India,"

# Generate text
result = generator(prompt, max_new_tokens=50, temperature=0.7, top_p=0.9)

# Print output
print(result[0]["generated_text"])
