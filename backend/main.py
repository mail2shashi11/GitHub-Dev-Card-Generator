import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from mcp_server import analyze_profile, generate_card_html, save_card, scrape_github

app = FastAPI(title="GitHub Dev Card Generator API")

default_origins = "http://localhost,http://127.0.0.1,http://localhost:3000,http://127.0.0.1:3000"
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", default_origins).split(",")
    if origin.strip()
]

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static directories exist
os.makedirs("static/cards", exist_ok=True)

# Mount static files to serve generated cards
app.mount("/static", StaticFiles(directory="static"), name="static")

class GenerateRequest(BaseModel):
    username: str

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/generate")
async def generate_card(request: GenerateRequest):
    username = request.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")

    card_path = f"static/cards/{username}.html"
    card_url = f"/static/cards/{username}.html"

    try:
        if os.path.exists(card_path):
            with open(card_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            return {
                "username": username,
                "card_url": card_url,
                "html": html_content,
                "agent_response": "Returned cached card.",
                "cached": True,
            }

        github_data = await scrape_github(username)
        if "error" in github_data:
            raise HTTPException(status_code=404, detail=github_data["error"])

        analysis = await analyze_profile(github_data)
        html_content = await generate_card_html(username, github_data, analysis)
        card_url = await save_card(username, html_content)

        return {
            "username": username,
            "card_url": card_url,
            "html": html_content,
            "agent_response": analysis.get("warning", "Card generated successfully."),
            "cached": False,
        }

    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/card/{username}")
async def get_card(username: str):
    card_path = f"static/cards/{username}.html"
    if not os.path.exists(card_path):
        raise HTTPException(status_code=404, detail="Card not found. Please generate it first.")
    
    with open(card_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    return {"html": content}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
