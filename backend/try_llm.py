from app.rag.llm import make_groq_llm

llm = make_groq_llm()
print("Key found:", llm is not None)
if llm:
    print(llm("Reply with just the word: ready"))