# chatbot based on fastapi (runs on swagger)

from fastapi import FastAPI, Request
from pydantic import BaseModel
from groq import Groq
from fastapi.responses import JSONResponse

# Initialize Groq client
client = Groq(api_key="YOUR-API-KEY")

# Initialize FastAPI app
app = FastAPI()

# Pydantic model to define input message structure
class ChatRequest(BaseModel):
    message: str

@app.get("/")
def read_root():
    return {"message": "LLM Chatbot API is running!"}

@app.post("/chat")
async def chat(data: ChatRequest):
    try:
        # Check if message is empty
        if not data.message:
            return JSONResponse(status_code=400, content={"error": "Message is required"})

        # Send to Groq LLaMA model
        completion = client.chat.completions.create(
            model="meta-llama/llama-4-maverick-17b-128e-instruct",
            messages=[{"role": "user", "content": data.message}]
        )

        # Extract model reply
        model_reply = completion.choices[0].message.content

        return {"reply": model_reply}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

#to run the app use: uvicorn chatbot_fastapi:app