# chatbot based on flaskapi (runs on postman)

from flask import Flask, request, jsonify
from flasgger import Swagger
from groq import Groq

# Initialize Groq client
client = Groq(api_key="YOUR-API-KEY")

# Initialize Flask app
app = Flask(__name__)

swagger = Swagger(app)
@app.route('/')
def home():
    return "LLM Chatbot API is running!"

@app.route('/chat', methods=['POST'])
def chat():
    try:
        # Get input message from JSON body
        user_input = request.json.get('message')

        # Check if message is empty
        if not user_input:
            return jsonify({"error": "Message is required"}), 400

        # Send to Groq LLaMA
        completion = client.chat.completions.create(
            model="meta-llama/llama-4-maverick-17b-128e-instruct",
            messages=[{"role": "user", "content": user_input}]
        )

        # Get model response
        model_reply = completion.choices[0].message.content

        return jsonify({"reply": model_reply})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)

#to run the app use: python chatbot_flaskapi.py