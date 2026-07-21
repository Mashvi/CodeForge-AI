import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_code_review(code: str):
    prompt = f"""
You are an expert software engineer.

Review the following code.

Provide:
1. Bugs
2. Security Issues
3. Performance Improvements
4. Code Quality Suggestions
5. Overall Rating (/10)

Code:
{code}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=1024,
    )

    return response.choices[0].message.content