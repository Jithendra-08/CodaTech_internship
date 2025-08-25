from groq import Groq
from pypdf import PdfReader

# Initialize Groq client
client = Groq(api_key="YOUR-API-KEY")

# Function: Extract text from PDF
def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

# Function: Split text into chunks
def chunk_text(text, chunk_size=10000, overlap=1000):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

# Function: Ask LLM with context
def ask_groq(context, query):
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # Groq Llama model
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that answers questions based only on the provided context."
            },
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {query}"
            }
        ]
    )
    return completion.choices[0].message.content

# Main flow
if __name__ == "__main__":
    # Step 1: Extract text
    pdf_path = "/path/of/document.pdf"  # Change this to your PDF file
    text = extract_text_from_pdf(pdf_path)

    # Step 2: Chunk the text
    chunks = chunk_text(text)

    # Step 3: User query
    while True:
      query = input("Ask a question about the document: ")
      if query.lower() == "exit":
        print("exit!")
        break
      if not query:
          continue

      context = "\n".join(chunks[:3])  # Take first 3 chunks
      answer = ask_groq(context, query)

      print("\nAnswer:", answer)