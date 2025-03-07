import requests
import os
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import json
from typing import List, Dict, Tuple, Optional
from load_FAISS_pkl import init_faiss, get_context_for_query
from dotenv import load_dotenv
from pathlib import Path


# using biomistral-7b for now
# API_URL = "https://api-inference.huggingface.co/models/BioMistral/BioMistral-7B"
API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-small" # testing other models


# get dir one level up from curr file
base_dir = Path(__file__).parent.parent

# load .env from base
load_dotenv(os.path.join(base_dir, '.env'))

# load api token
HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "")
# Debug: Check if token was loaded and what it looks like
print(f"Token loaded: {'Yes' if HUGGINGFACE_API_TOKEN else 'No'}")
print(f"Token first 10 chars: {HUGGINGFACE_API_TOKEN[:10]}...")
headers = {"Authorization": f"Bearer {HUGGINGFACE_API_TOKEN}"} if HUGGINGFACE_API_TOKEN else {}
# Debug: Check header
print(f"Authorization header: {headers.get('Authorization', 'None')}")
# load embedding model locally
model = SentenceTransformer('all-MiniLM-L6-v2')

def query_biomistral(prompt: str) -> str:
    """
    Query the BioMistral7B model with a given prompt.
    
    Parameters:
        prompt (str): The prompt to send to the model
        
    Returns:
        str: The generated response
    """
    payload = {
        "inputs": prompt,
        "parameters": { # these params can be tuned
            "max_new_tokens": 512,
            "temperature": 0.7,
            "top_p": 0.95,
            "do_sample": True
        }
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        if response.status_code != 200:
            print(f"Error querying BioMistral7B: { \
                response.status_code} - {response.text}")
            return "Sorry, there was an error processing your request. Please try again later."
        
        result = response.json()
        # format based on HF API
        if isinstance(result, list) and result and "generated_text" in result[0]:
            return result[0]["generated_text"]
        else:
            # need to clarify what BioMistral7B returns exactly
            return str(result)
    except Exception as e:
        print(f"Exception while querying BioMistral7B: {e}")
        return "Sorry, an unexpected error occurred. Please try again later."

def generate_rag_prompt(query: str, contexts: List[Dict]) -> str:
    """
    Generate a RAG prompt combining the query and retrieved contexts.
    
    Parameters:
        query (str): The user's original query
        contexts (List[Dict]): List of context dictionaries from search
        
    Returns:
        str: The formatted prompt for the LLM
    """
    # split up prompt init to best try to stay within bounds for PEP8 
    prompt = "You are a helpful assistant for McKinley Health Center. "
    prompt += "Answer the following query based on the provided information "
    prompt += "only. If you cannot find the answer in the provided information,"
    prompt += " admit that you don't know rather than making up "
    prompt += "information.\n\n"
    
    # add in contexts retrieved from FAISS
    prompt += "Here is information that might help answer the query:\n"
    for ctx in contexts:
        prompt += f"--- Information from {ctx['title']} ---\n"
        # limit context length bc of token limit
        prompt += f"{ctx['text'][:1000]}...\n\n"
    
    # add user query into prompt
    prompt += f"Query: {query}\n"
    prompt += "Response:"
    
    return prompt

def process_query(query: str) -> Dict:
    """
    Process a user query through the RAG system and return the result.
    
    Parameters:
        query (str): The user's query
        
    Returns:
        Dict containing the response and metadata
    """
    # get contexts from FAISS
    contexts = get_context_for_query(query)
    
    # generate rag prompt using FAISS
    rag_prompt = generate_rag_prompt(query, contexts)
    
    # actually query LLM
    llm_response = query_biomistral(rag_prompt)
    
    # return the response and metadata
    return {
        "query": query,
        "response": llm_response,
        "sources": [{"title": ctx["title"], "url": ctx["url"]} for ctx in contexts]
    }

# Example of usage for testing
if __name__ == "__main__":
    
    test_query = "What mental health services are available at McKinley Health Center?"
    result = process_query(test_query)
    
    print("Query:", result["query"])
    print("\nResponse:", result["response"])
    print("\nSources:")
    for source in result["sources"]:
        print(f"- {source['title']} ({source['url']})")  