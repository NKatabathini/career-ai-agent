import os
import requests

def search_linkedin_jobs(keyword: str, location: str = "United States"):
    api_key = os.getenv("RAPIDAPI_KEY")
    api_host = os.getenv("RAPIDAPI_HOST", "linkedin-data-api.p.rapidapi.com")
    
    if not api_key or api_key == "replace_me":
        raise ValueError("RAPIDAPI_KEY is not configured in .env")

    # This endpoint is specific to Real-Time LinkedIn Scraper API
    url = f"https://{api_host}/search-jobs"
    querystring = {"keywords": keyword, "location": location}

    headers = {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": api_host
    }

    response = requests.get(url, headers=headers, params=querystring)
    response.raise_for_status()
    
    data = response.json()
    print("API RESPONSE:", data)
    
    if isinstance(data, list):
        return data
    elif isinstance(data, dict):
        jobs = data.get("data")
        if jobs is None:
            return []
        return jobs
    return []
