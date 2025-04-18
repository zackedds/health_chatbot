from FAISS_LLM_interface_prompted import process_query_and_format_result

def main():
    result = process_query_and_format_result("hi chatbot. how are you?")
    print(result)

if __name__ == "__main__":
    main()