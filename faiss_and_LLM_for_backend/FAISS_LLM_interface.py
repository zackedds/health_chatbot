import requests
import os
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer, CrossEncoder
import json
from typing import List, Dict, Tuple, Optional
from .load_FAISS_pkl import init_faiss, get_context_for_query
from dotenv import load_dotenv
from pathlib import Path
import ast
# uncomment method below if want to include summaries of contexts
# from transformers import pipeline


# other potential models
# API_URL = "https://api-inference.huggingface.co/models/BioMistral/BioMistral-7B"
# API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-small" # testing other models
# API_URL ="https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
# API_URL = "https://api-inference.huggingface.co/models/tiiuae/falcon-7b-instruct"

API_URL = "https://router.huggingface.co/nebius/v1/chat/completions"


# get dir one level up from curr file
base_dir = Path(__file__).parent.parent

# load .env from base
load_dotenv(os.path.join(base_dir, '.env'))

# load api token
HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "")
# Debug: Check if token was loaded and what it looks like
# print(f"Token loaded: {'Yes' if HUGGINGFACE_API_TOKEN else 'No'}")
# print(f"Token first 10 chars: {HUGGINGFACE_API_TOKEN[:10]}...")
headers = {"Authorization": f"Bearer {HUGGINGFACE_API_TOKEN}"} if HUGGINGFACE_API_TOKEN else {}
# Debug: Check header
# print(f"Authorization header: {headers.get('Authorization', 'None')}")
# load embedding model locally
model = SentenceTransformer('all-MiniLM-L6-v2')

# uncomment method below if want to include summaries of contexts
# # load summary model
# summariser = pipeline(
#     "summarization",
#     model="facebook/bart-large-cnn",
#     device = 0 if torch.cuda.is_available() else -1
# )

def query_biomistral(prompt: str, user_query: str) -> str:
    """
    Query the Hugging Face API and return the model-generated response
    """
    payload = {
        # "inputs": prompt,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "parameters": {
            "max_new_tokens": 256,
            "temperature": 0.6,
            "top_p": 0.85,
            "do_sample": True
        },
        "model": "aaditya/Llama3-OpenBioLLM-70B"
    }

    # TODO: Improve request robustness
    # - Implement retries a backoff incase of API faliures.
    # - Add timeout handling to prevent hanging requests.
    # - Handle and log different HTTP error codes.
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        if response.status_code != 200:
            print(f"Error querying model: {response.status_code} - {response.text}")
            return "Sorry, there was an error processing your request."

        result = response.json()

        if isinstance(result, list) and "generated_text" in result[0]:
            full_response = result[0]["generated_text"].strip()

            # Remove query from LLM response
            if full_response.lower().startswith(user_query.lower()):
                full_response = full_response[len(user_query):].strip()

            return full_response

        return str(result)

    except Exception as e:
        print(f"Exception while querying model: {e}")
        return "Sorry, an unexpected error occurred."
    
def rerank_contexts(query: str, contexts: List[Dict], top_k: int = 3) -> List[Dict]:
    """
    Use a cross-encoder to re-rank the retrieved contexts based on relevance.

    Parameters:
        query (str): The user's original query
        contexts (List[Dict]): List of context dictionaries from search
        top_k (int): Number of top ranked contexts to return once re-ranked
        
    Returns:
        List[Dict]: A list of the top_k context dictionaries ranked based on
                    the cross-encoder.
    """
    # load encoder on device
    cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
    # iterate thru each (q, c) pair and get relevance scores
    scores = cross_encoder.predict([(query, ctx['text']) for ctx in contexts])
    # append scorefs to contexts
    for idx, ctx in enumerate(contexts):
        ctx['score'] = scores[idx]
    # sort contexts by score
    sorted_contexts = sorted(contexts, key=lambda x: x['score'], reverse=True)
    # return top_k results
    return sorted_contexts[:top_k]

# uncomment method below if want to include summaries of contexts
# def summarize_context(text: str, *, max_tokens: int = 1000) -> str:
#     """
#     Summarise a context snippet using a dedicated summariser model.
#     Results are cached via an MD5 hash of the raw text.
#     """
#     # ---- caching ---------------------------------------------------------
#     key = hashlib.md5(text.encode("utf-8")).hexdigest()
#     if key in summary_cache:
#         return summary_cache[key]
#     # ---------------------------------------------------------------------

#     # ---- truncate so we never feed >1024 tokens to BART ------------------
#     snippet = text[:max_tokens]
#     # ---------------------------------------------------------------------

#     try:
#         summary = summariser(
#             snippet,
#             max_length=130,     # summariser‑specific kwargs
#             min_length=30,
#             do_sample=False,
#         )[0]["summary_text"]
#     except Exception as e:
#         logger.warning(f"Summariser failed ({e}); falling back to first 3 sentences.")
#         summary = " ".join(snippet.split(".")[:3]) + "."

#     summary_cache[key] = summary
#     return summary

def generate_rag_prompt(query: str, contexts: List[Dict], conversation_history: Optional[List[Dict]] = None) -> str:
    """
    Generate a RAG prompt combining the query and retrieved contexts.
    
    Parameters:
        query (str): The user's original query
        contexts (List[Dict]): List of context dictionaries from search
        conversation_history (List[Dict]): List of previous queries and responses from this session.
        
    Returns:
        str: The formatted prompt for the LLM
    """
    # split up prompt init to best try to stay within bounds for PEP8 
    # prompt = (
    #     "You are an information extractor. "
    #     "Using ONLY the following website excerpts, extract and return the sentences that directly answer the query. "
    #     "Do not add any additional generic medical disclaimers, but feel free to point the user to sources they might find useful."
    #     "Format this in a way such that it sounds conversational, rather than you quoting the provided excerpts."
    #     "If none of the provided excerpts contain an answer, simply respond: 'No relevant information available.'\n\n"
    # )
    prompt = (
        "You are a friendly and knowledgeable assistant. Based on the following website excerpts, please provide a conversational and comprehensive answer to the query. "
        "Instead of just repeating the text, synthesize the information into a coherent narrative and feel free to ask follow-up questions if relevant. "
        "Make sure the answer is engaging and helpful without adding unnecessary disclaimers.\n\n"
    )
    # Give LLM context of entire conversation (for token constraints may need to limit in future)
    if conversation_history:
        prompt += "Previous conversation:\n"
        for turn in conversation_history:
            prompt += f"User: {turn['query']}\nAssistant: {turn['response']}\n"
        prompt += "\n"
    # add in contexts retrieved from FAISS
    prompt += "Here is information that might help answer the query:\n"
    for ctx in contexts:
        prompt += f"--- Information from {ctx['title']} ---\n"
        # limit context length bc of token limit
        prompt += f"{ctx['text'][:1000]}...\n\n"

    # uncomment code below if want to include summaries as context
    # prompt += "Here is information that might help answer the query:\n"
    # for ctx in contexts:
    #     # Generate or use precomputed summary for each context (parent)
    #     parent_summary = summarize_context(ctx['text'])
    #     prompt += f"--- Information from {ctx['title']} ---\n"
    #     prompt += f"Summary: {parent_summary}\n"
    #     prompt += f"Details: {ctx['text'][:500]}...\n\n"
    
    # add user query into prompt
    prompt += f"Query: {query}\n"
    
    return prompt

def process_query(query: str, conversation_history: Optional[List[Dict]] = None) -> Dict:
    """
    Runs a user query through the RAG pipeline and returns the model's response with sources.

    Steps:
    - Uses FAISS to retrieve semantically similar document chunks.
    - Re-ranks the retrieved documents using a cross-encoder model for relevance.
    - Constructs a context-aware prompt (optionally including conversation history).
    - Queries the selected LLM via Hugging Face's API.
    - Returns the original query, the LLM-generated response, and the list of source URLs.

    Parameters:
        query (str): The user's question or statement.
        conversation_history (Optional[List[Dict]]): A list of previous interactions.

    Returns:
        Dict: {
            'query': str,
            'model_response': str,
            'sources': List[Dict{'title': str, 'url': str}]
        }
    """

    # Get candidate contexts based on vector-retrieval
    contexts = get_context_for_query(query)
    
    # Re-rank contexts using a cross-encoder, which calculates based on self-attention mechanisms
    contexts = rerank_contexts(query, contexts, top_k=3)

    # Generate RAG prompt, including convo history if it exists
    rag_prompt = generate_rag_prompt(query, contexts, conversation_history=conversation_history)

    # Query LLM while passing the original user query to strip repetition. WIP, need to fix the stripping functionality
    llm_response = query_biomistral(rag_prompt, query)

    return {
        "query": query,
        "model_response": llm_response.strip(),  # Ensure only the model's response is returned
        "sources": [{"title": ctx["title"], "url": ctx["url"]} for ctx in contexts],
    }

# Example of usage for testing
if __name__ == "__main__":
    test_query = "What mental health services are available at McKinley Health Center?"
    # test_query = "can i talk to someone about my anxiety?"
    result = process_query(test_query)

    print("\n**Query:**", result["query"])
    # print("\n**Model Response:**\n", json.loads(result["model_response"])["choices"][0]["message"]["content"])  # Fixed model response
    print("\n**Model Response:**\n", ast.literal_eval(result["model_response"])["choices"][0]["message"]["content"])
    print("\n**Sources:**")
    for source in result["sources"]:
        print(f"- {source['title']} ({source['url']})")

# TODO: generate summaries for each of the pages and can append those 
# summaries to the prompt 
# Text splitters in the vector DB, parent-child text splitting, child is psec
# feed child for spec retrieval, feed parent to final of pipeline to get user response
# child is raw info, 
# cross-encoder re-ranking
# langchain is another rag option
# get top k results, from those you can query the LLM to get the most relevant
# facts for the user query along with the child text, then you query the llm 
# again with the most relevant facts, along with generated summaries, and the 
# parent text to give a more user friendly response
# also implement memory 