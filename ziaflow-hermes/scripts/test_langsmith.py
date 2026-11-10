import os
import urllib.request

api_key = os.environ["LANGSMITH_API_KEY"]
endpoint = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")

req = urllib.request.Request(f"{endpoint}/info", headers={"x-api-key": api_key})
try:
    with urllib.request.urlopen(req) as resp:
        print("LangSmith /info response code:", resp.status)
        print("Response body:", resp.read().decode("utf-8")[:300])
except Exception as e:
    print("Error querying LangSmith:", e)
