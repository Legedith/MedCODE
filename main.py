import json
from collections import defaultdict
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict, Any
from llm import get_meddra_codes_from_llms

class PatientNarrative(BaseModel):
    narrative: str
    models: List[str]

app = FastAPI()

# Mount the 'static' directory
app.mount("/static", StaticFiles(directory="static"), name="static")

def process_llm_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Processes raw LLM responses to group by PT and calculate confidence."""
    pt_counts = defaultdict(lambda: {'count': 0, 'llts': set()})
    parsed_results = []

    for result in results:
        parsed_data = None
        if result.get("data"):
            try:
                # The actual response is a JSON string within the 'data' field
                parsed_data = json.loads(result["data"])
                if 'pt_name' in parsed_data and 'llt_name' in parsed_data and 'llt_code' in parsed_data:
                    pt = parsed_data['pt_name']
                    pt_counts[pt]['count'] += 1
                    llt_info = f"{parsed_data['llt_name']} ({parsed_data['llt_code']})"
                    pt_counts[pt]['llts'].add(llt_info)
            except (json.JSONDecodeError, TypeError):
                # Handle cases where the data is not valid JSON
                parsed_data = {"error": "Invalid JSON format from model"}

        # Keep track of individual results for detailed view
        parsed_results.append({
            "model": result["model"],
            "data": parsed_data,
            "error": result.get("error")
        })

    # Format the aggregated results
    aggregated = [
        {
            "pt_name": pt,
            "confidence": data['count'],
            "llts": sorted(list(data['llts']))
        } for pt, data in pt_counts.items()
    ]

    # Sort by confidence, then alphabetically by PT name
    aggregated.sort(key=lambda x: (-x['confidence'], x['pt_name']))

    return {"aggregated": aggregated, "individual": parsed_results}

@app.post("/code")
def get_codes(narrative: PatientNarrative):
    raw_results = get_meddra_codes_from_llms(narrative.models, narrative.narrative)
    processed_results = process_llm_results(raw_results)
    return processed_results

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')