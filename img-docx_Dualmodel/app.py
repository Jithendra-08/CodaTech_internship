import streamlit as st
from groq import Groq
from pypdf import PdfReader
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration

# -------------------------------
# CONFIG
# -------------------------------
st.set_page_config(layout="wide", page_title="AI Multi-Tool: QA + Image Captioning")

# Groq Client
client = Groq(api_key="YOUR-API-KEY")  # <- replace with your API key

# Load BLIP model for Image Captioning (only once)
@st.cache_resource
def load_blip_model():
    processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-large")
    model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-large")
    return processor, model

processor, blip_model = load_blip_model()

# -------------------------------
# PDF Functions
# -------------------------------
def extract_text_from_pdf(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def chunk_text(text, chunk_size=10000, overlap=1000):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def ask_groq(context, query):
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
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

# -------------------------------
# Layout: 2 Columns
# -------------------------------
st.title("🤖 AI Multi-Tool: QA Chatbot + Image Captioning")

col1, col2 = st.columns(2)

# -------------------------------
# LEFT: QA Chatbot
# -------------------------------
with col1:
    st.header("📖 QA Chatbot (PDF)")

    uploaded_pdf = st.file_uploader("Upload a PDF", type=["pdf"], key="pdf_uploader")

    if uploaded_pdf:
        text = extract_text_from_pdf(uploaded_pdf)
        chunks = chunk_text(text)

        query = st.text_input("Ask a question about the document:")

        if st.button("Get Answer"):
            if query.strip() == "":
                st.warning("Please enter a question.")
            else:
                context = "\n".join(chunks[:3])  # Using first 3 chunks for now
                answer = ask_groq(context, query)
                st.success("Answer:")
                st.write(answer)

# -------------------------------
# RIGHT: Image Captioning
# -------------------------------
with col2:
    st.header("🖼️ Image Captioning")

    uploaded_img = st.file_uploader("Upload an Image", type=["jpg", "jpeg", "png"], key="img_uploader")

    if uploaded_img:
        image = Image.open(uploaded_img).convert("RGB")
        st.image(image, caption="Uploaded Image", use_container_width=True)

        inputs = processor(image, "", return_tensors="pt")
        output = blip_model.generate(**inputs)
        caption = processor.decode(output[0], skip_special_tokens=True)

        st.success("Generated Caption:")
        st.write(caption)
