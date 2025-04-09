import sys
from faiss_and_LLM_for_backend.FAISS_LLM_interface import process_query

def process_query_and_format_result(query : str, conversation_history=None) -> str:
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