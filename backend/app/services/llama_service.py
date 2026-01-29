
from openai import OpenAI


client = OpenAI(
    base_url="http://127.0.0.1:8080",
    api_key="not-needed"               
)

def run_llama(
    prompt: str,
    context: str | None = None,
    model: str = "mistral-7b-instruct-v0.1.Q4_0",
    max_tokens: int = 256,
    temperature: float = 0.7
) -> str:
   
    try:
        # Prepend context to prompt if provided
        full_prompt = f"{context}\n\n{prompt}" if context else prompt

        # Debug log (optional)
        print(f"[DEBUG] run_llama called with prompt length: {len(full_prompt)}")

        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": full_prompt}],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error communicating with llama.cpp server: {e}"
