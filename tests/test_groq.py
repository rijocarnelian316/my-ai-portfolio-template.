import os
from dotenv import load_dotenv
from groq import Groq

# Load API key
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: Groq API key not found.")

else:
    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": "Reply with exactly: Groq connection successful!"
                }
            ],
            temperature=0
        )

        print(response.choices[0].message.content)

    except Exception as e:
        print("Groq connection failed.")
        print("Error:", e)