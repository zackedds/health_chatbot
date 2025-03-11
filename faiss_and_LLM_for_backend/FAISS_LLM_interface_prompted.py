import sys
from FAISS_LLM_interface import process_query

def main():
    print("\nType your query below.\n")

    query = input("Enter your query: ")

    result = process_query(query)

    # Print the output in a clear, chat-like format
    print("\nQuery:", result["query"])
    print("\nModel Response:\n", result["model_response"])
    print("\nSources:")
    for source in result["sources"]:
        print(f"- {source['title']} ({source['url']})")

if __name__ == "__main__":
    main()