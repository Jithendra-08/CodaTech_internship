from together import Together

client = Together(api_key="YOUR-API-KEY")
while True:
    response = client.chat.completions.create(
        model="meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",   
        messages=[
        {
            "role": "user",
            "content": input("you: ")
        }
        ]
    )
    if response.choices[0].message.content == "exit":
        break
    else:
        print("chatbot:",response.choices[0].message.content)
