import sys
from .FAISS_LLM_interface import process_query

def process_query_and_format_result(query : str) -> str:
    result = process_query(query)
    return_string = ""
    return_string += f"\n🔎 Query: {result['query']}"
    return_string += f"\n🤖 Model Response:\n {result['model_response']}"
    return_string += "\n🔗 Sources:"
    for source in result["sources"]:
        return_string += f"\n- {source['title']} ({source['url']})"
    return return_string

if __name__ == "__main__":
    print("Welcome to the FAISS + LLM Chatbot!")
    while True:
        try:
            query = input("\nEnter your query (or type 'exit' or 'q' to quit): ")
            if query.lower() in {"exit", "q"}:
                break
            result = process_query_and_format_result(query)
            print(result)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"An error occurred: {e}")