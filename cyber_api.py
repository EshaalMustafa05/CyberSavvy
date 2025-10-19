from fastapi import FastAPI, Header, HTTPException

app = FastAPI()

API_KEY = "AIzaSyAPZLvwHx4ib-8K-xM5Vai1j32LBFwiydQ"

@app.get("/threat-feed")
def get_threat_feed(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    return {
        "threats": [
            {"name": "FakeMalware.A", "severity": "high"},
            {"name": "PortScanTool.X", "severity": "medium"},
        ]
    }
