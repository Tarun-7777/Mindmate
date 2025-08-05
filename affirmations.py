from transformers import pipeline

pipe = pipeline("text2text-generation", model="google/flan-t5-small")

def generate_affirmation(prompt="Give me a short positive affirmation."):
    result = pipe(prompt, max_new_tokens=50)
    return result[0]['generated_text'].strip()
