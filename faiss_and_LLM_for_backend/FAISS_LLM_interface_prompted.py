import sys
from faiss_and_LLM_for_backend.FAISS_LLM_interface import process_query

def process_query_and_format_result(query : str, conversation_history=None) -> str:
    """
    Processes a user query through the full RAG pipeline and returns a formatted response.

    This function is the main interface between the Flask app and the underlying system.
    It calls the core `process_query()` function, which:
    - Retrieves relevant context from scraped data via FAISS
    - Re-ranks results using a cross-encoder
    - Constructs a prompt and queries the Hugging Face LLM API
    - Returns a structured dictionary with the model response and sources

    The output of this function is a human-readable string that includes:
    - The original query
    - The model-generated response
    - A list of top-ranked sources (titles + URLs)

    Parameters:
        query (str): The user's query text
        conversation_history (List[Dict], optional): Past interactions for context-aware responses

    Returns:
        Tuple[str, Dict]: 
            - A formatted string response
            - The full response dictionary including 'query', 'model_response', and 'sources'
    """


    result = process_query(query, conversation_history=conversation_history)
    return_string = ""
    return_string += f"\n🔎 Query: {result['query']}"
    return_string += f"\n🤖 Model Response:\n {result['model_response']}"
    return_string += "\n🔗 Sources:"
    for source in result["sources"]:
        return_string += f"\n- {source['title']} ({source['url']})"
    return return_string, result

if __name__ == "__main__":
    print("Welcome to the FAISS + LLM Chatbot!")
    while True:
        try:
            query = input("\nEnter your query (or type 'exit' or 'q' to quit): ")
            if query.lower() in {"exit", "q"}:
                break
            result, result_dict = process_query_and_format_result(query)
            print(result)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"An error occurred: {e}")