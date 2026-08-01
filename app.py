"""Analytics Dashboard API - FastAPI application entry point

A simple Python FastAPI web application that provides analytics data by country 
and stores information in Azure Table Storage.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routes import router

app = FastAPI(
    title="Analytics Dashboard API",
    description="Analytics dashboard that provides regional data and stores in Azure Table Storage",
    version="1.0.0"
)

# Include routes
app.include_router(router)

# Mount static files (CSS, JS, etc)
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
