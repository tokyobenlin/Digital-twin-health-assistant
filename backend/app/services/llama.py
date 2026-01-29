if __name__ == "__main__":
    import requests

    prompt = "Hello, how are you?"
    url = "http://127.0.0.1:8080/v1/completions"  # Llama server endpoint

    payload = {
        "prompt": prompt,
        "max_tokens": 50,
        "temperature": 0.7
    }

    response = requests.post(url, json=payload)
    print(response.json())
