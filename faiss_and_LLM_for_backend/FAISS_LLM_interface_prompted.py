import sys
from faiss_and_LLM_for_backend.FAISS_LLM_interface import process_query

def process_query_and_format_result(query : str) -> str:
    result = process_query(query)
    return_string = ""
    return_string += f"\n🔎 Query: {result["query"]}"
    return_string += f"\n🤖 Model Response:\n {result["model_response"]}"
    return_string += "\n🔗 Sources:"
    for source in result["sources"]:
        return_string += f"- {source['title']} ({source['url']})"
    return return_string

