"""
RSMarket - RuneScape Prediction Market
Run this file to start the development server.
"""

import uvicorn

if __name__ == "__main__":
    print("Starting RSMarket - RuneScape Prediction Market")
    print("=" * 50)
    print("Open http://localhost:8000 in your browser")
    print("API docs available at http://localhost:8000/docs")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

