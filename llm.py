import os
import requests
from dotenv import load_dotenv
from typing import List, Dict, Any

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_API_BASE = "https://openrouter.ai/api/v1"

def get_llm_response(model: str, narrative: str) -> Dict[str, Any]:
    """
    Calls a single LLM on OpenRouter with retry logic and returns its structured response.
    """
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    })

    prompt = f"""
    You are an expert medical coder specializing in MedDRA terminology.
    Analyze the following patient narrative and identify the most relevant medical event.
    Return a single JSON object with the following three keys:
    - "llt_code": The 8-digit Lowest Level Term (LLT) code as a string.
    - "llt_name": The name of the Lowest Level Term (LLT) as a string.
    - "pt_name": The name of the corresponding Preferred Term (PT) as a string.

    Patient Narrative: "{narrative}"
    """

    for attempt in range(2): # Retry once if it fails
        try:
            response = session.post(
                f"{OPENROUTER_API_BASE}/chat/completions",
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                },
                timeout=30 # 30-second timeout
            )
            response.raise_for_status() # Raise an exception for bad status codes
            return {"model": model, "data": response.json()['choices'][0]['message']['content']}
        except requests.exceptions.RequestException as e:
            if attempt == 1:
                return {"model": model, "error": str(e)}
    return {"model": model, "error": "Request failed after multiple retries."}

import concurrent.futures

def get_meddra_codes_from_llms(models: List[str], narrative: str) -> List[Dict[str, Any]]:
    """
    Orchestrates concurrent calls to multiple LLMs using a thread pool.
    """
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(models)) as executor:
        # Map the get_llm_response function to the models and narrative
        future_to_model = {executor.submit(get_llm_response, model, narrative): model for model in models}
        for future in concurrent.futures.as_completed(future_to_model):
            try:
                data = future.result()
                results.append(data)
            except Exception as exc:
                model = future_to_model[future]
                results.append({"model": model, "error": f"An exception occurred: {exc}"})
    return results