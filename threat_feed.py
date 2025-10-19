import requests
import json
from pathlib import Path

# Use a raw string (r"...") or forward slashes for Windows paths
DASHBOARD_DATA_PATH = Path(r"C:\CyberTechSavyFINAL\dashboard\data.json")

def get_threat_intel():
    url = "http://127.0.0.1:8000/threat-feed"
    headers = {"x-api-key": "AIzaSyAE2Lya_40ANEGQou5588hshZecI66j_Fc"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
    except Exception as e:
        # Network error
        data = {
            "summary": {"errors": 1},
            "agents": [],
            "tasks": [],
            "logs": [
                {"timestamp": "N/A", "level": "ERROR", "message": f"Request failed: {str(e)}"}
            ]
        }
    else:
        if response.status_code == 200:
            try:
                data = response.json()
            except Exception:
                # JSON parsing failed
                data = {
                    "summary": {"errors": 1},
                    "agents": [],
                    "tasks": [],
                    "logs": [
                        {"timestamp": "N/A", "level": "ERROR", "message": "Invalid JSON returned by API"}
                    ]
                }
        else:
            # Non-200 HTTP error
            data = {
                "summary": {"errors": 1},
                "agents": [],
                "tasks": [],
                "logs": [
                    {"timestamp": "N/A", "level": "ERROR", "message": f"Failed to fetch feed: {response.text}"}
                ]
            }

    # Save JSON so Streamlit can read it
    DASHBOARD_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DASHBOARD_DATA_PATH, "w") as f:
        json.dump(data, f, indent=2)

    print(f"Data saved to {DASHBOARD_DATA_PATH}")
    return data


if __name__ == "__main__":
    get_threat_intel()
