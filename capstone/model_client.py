import os
import sys

def get_client_and_Model():
    """
    returns (client, model, backend). client exposes .chat.completions.create(...) with same signature regardless of backend.
    """
    backend=os.environ.get("LLM_BACKEND","ollama" if not os.environ.get("GROQ_API_KEY") else "groq").lower()

    if backend=="groq":
        from groq import Groq
        client=Groq(api_key=os.environ.get("GROQ_API_KEY"))
        model=os.environ.get("GROQ_MODEL","llama-3.1-8b-instant")
        return client, model, "groq"
    
    #olama via its openai compatable endpoint
    #same base_url pattern used by the Autogen/Langgraph labs' config_lits:
    #http://localhost:11434/v1 - the api_key is a required byt unchecked
    #placeholder ,exactly like those in labs
    from openai import OpenAI
    base_url=os.environ.get("OLLAMA_BASE_URL","http://localhost:11434/v1")
    # amazonq-ignore-next-line
    client=OpenAI(base_url=base_url,api_key="ollama")
    model=os.environ.get("OLLAMA_MODEL","qwen3:8b")
    return client, model, "ollama"

def check_connection(client, model, backend):
    """
    Check if the connection to the LLM backend is working by sending a test prompt.
    """
    try:
        # amazonq-ignore-next-line
        client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "say ok in one word"}],
            max_tokens=50)
        print("after api call")
        return True
    except Exception as e:
        if backend=="ollama":
            print(f"\nError connecting to Ollama at {client.base_url}. Make sure the Ollama server is running and accessible.\n", file=sys.stderr)
            print(f"   1) is it running? -> ollama serve", file=sys.stderr)
            print(f"   2) is the model pulled? -> ollama pull {model}", file=sys.stderr)
        else:
            print(f"\nError: could not reach Groq.", file=sys.stderr)
            print(f"   check if GROQ_API_KEY is set and valid, and that the model {model} is available.", file=sys.stderr)
        return False