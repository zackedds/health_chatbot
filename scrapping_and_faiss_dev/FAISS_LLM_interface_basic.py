import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file (assumes .env is in the same directory or adjust the path)
load_dotenv()

# Get the Hugging Face API token from the environment
HF_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")
if not HF_API_TOKEN:
    raise ValueError("HUGGINGFACE_API_TOKEN not found. Please set it in your .env file.")

# Set up headers for the API call
headers = {
    "Authorization": f"Bearer {HF_API_TOKEN}"
}

# Define the API URL for the chosen lightweight model
API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-small"

def query_model(prompt: str) -> str:
    """
    Query the Hugging Face model with the provided prompt and return the generated response.
    """
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 150,   # Lower token count suitable for this model
            "temperature": 0.7,
            "top_p": 0.95,
            "do_sample": True,
        }
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        if response.status_code != 200:
            print(f"Error: {response.status_code} - {response.text}")
            return "Sorry, there was an error processing your request."
        result = response.json()
        # The API typically returns a list with a dict containing "generated_text"
        if isinstance(result, list) and result and "generated_text" in result[0]:
            return result[0]["generated_text"]
        else:
            return str(result)
    except Exception as e:
        print(f"Exception occurred: {e}")
        return "Sorry, an unexpected error occurred."

def main():
    prompt = input("Enter your prompt: ")
    print("Querying model...")
    response_text = query_model(prompt)
    print("\nResponse:")
    print(response_text)

if __name__ == "__main__":
    main()