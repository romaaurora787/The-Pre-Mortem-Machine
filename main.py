from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import datetime

app = FastAPI(title="The Pre-Mortem Machine")

# Mock Data
MOCK_DATA = {
    "companies": [
        {"ticker": "AAPL", "score": 85, "rank": 1},
        {"ticker": "GOOGL", "score": 78, "rank": 2},
        {"ticker": "MSFT", "score": 92, "rank": 3},
        {"ticker": "AMZN", "score": 65, "rank": 4},
        {"ticker": "TSLA", "score": 45, "rank": 5},
    ],
    "reports": {
        "AAPL": {
            "ticker": "AAPL",
            "title": "Post-Mortem: iPhone 16 Launch Bottleneck",
            "summary": "Supply chain disruption in the sensor module led to a 20% delay in shipments during Q4.",
            "date": "2026-03-20"
        },
        "GOOGL": {
            "ticker": "GOOGL",
            "title": "Post-Mortem: AI Search Latency Peak",
            "summary": "Increased inference latency during peak hours resulted in 5% drop in user engagement.",
            "date": "2026-03-15"
        }
    },
    "canary": [
        {"indicator": "Input Cost Inflation", "severity": "High", "rank": 1},
        {"indicator": "Regulatory Scrutiny (EU)", "severity": "Medium", "rank": 2},
        {"indicator": "Cloud Growth Deceleration", "severity": "Low", "rank": 3}
    ],
    "blame_chain": {
        "TSLA": {
            "ticker": "TSLA",
            "path": [
                {"step": "Logistics Hub", "issue": "Strike"},
                {"step": "Final Assembly", "issue": "Part Shortage"},
                {"step": "Delivery Center", "issue": "Inventory Backlog"}
            ]
        }
    },
    "live_p3": {
        "status": "Online",
        "timestamp": datetime.datetime.now().isoformat(),
        "market_data": [
            {"S": "AAPL", "p": 150.00, "v": 2500, "s": 100, "t": datetime.datetime.now().isoformat()},
            {"S": "GOOGL", "p": 2800.00, "v": 1200, "s": 50, "t": datetime.datetime.now().isoformat()},
            {"S": "TSLA", "p": 750.00, "v": 5000, "s": 25, "t": datetime.datetime.now().isoformat()}
        ],
        "alerts": [
            {"type": "volatility", "ticker": "TSLA", "message": "High volatility detected"}
        ]
    }

}

# Global state to hold last known data for error handling
LAST_KNOWN_DATA = MOCK_DATA.copy()

@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        # If any endpoint fails, return last known data with stale flag
        # For simplicity in this mock, we detect the path and return the corresponding data section
        path = request.url.path
        stale_response = {"stale": True}
        
        if path == "/companies":
            stale_response["data"] = LAST_KNOWN_DATA["companies"]
        elif path.startswith("/company/"):
            ticker = path.split("/")[-1]
            stale_response["data"] = LAST_KNOWN_DATA["reports"].get(ticker, "No report available")
        elif path == "/canary":
            stale_response["data"] = LAST_KNOWN_DATA["canary"]
        elif path.startswith("/blame-chain/"):
            ticker = path.split("/")[-1]
            stale_response["data"] = LAST_KNOWN_DATA["blame_chain"].get(ticker, "No chain available")
        elif path == "/live":
            stale_response["data"] = LAST_KNOWN_DATA["live_p3"]
        else:
            stale_response["message"] = f"Error during processing: {str(exc)}"
            
        return JSONResponse(status_code=200, content=stale_response)

@app.get("/companies")
async def get_companies():
    # Simulate potential failure
    # if random.choice([True, False]): raise ValueError("Simulated failure")
    return {"stale": False, "data": MOCK_DATA["companies"]}

@app.get("/company/{ticker}")
async def get_company_report(ticker: str):
    report = MOCK_DATA["reports"].get(ticker.upper())
    if not report:
        raise HTTPException(status_code=404, detail="Company not found")
    return {"stale": False, "data": report}

@app.get("/canary")
async def get_canary():
    return {"stale": False, "data": MOCK_DATA["canary"]}

@app.get("/blame-chain/{ticker}")
async def get_blame_chain(ticker: str):
    chain = MOCK_DATA["blame_chain"].get(ticker.upper())
    if not chain:
        raise HTTPException(status_code=404, detail="Blame chain not found for ticker")
    return {"stale": False, "data": chain}

@app.get("/live")
async def get_live():
    # Update live data update time and individual tick times for simulation
    now = datetime.datetime.now().isoformat()
    MOCK_DATA["live_p3"]["timestamp"] = now
    for tick in MOCK_DATA["live_p3"]["market_data"]:
        tick["t"] = now
    
    return {"stale": False, "data": MOCK_DATA["live_p3"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
