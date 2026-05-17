import os
import httpx
import json
import google.generativeai as genai
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
from collections import Counter

load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
model = genai.GenerativeModel(GEMINI_MODEL)

mcp = FastMCP("GitHubDevCard")

GITHUB_API_URL = "https://api.github.com"
HEADERS = {}
if token := os.getenv("GITHUB_TOKEN"):
    HEADERS["Authorization"] = f"token {token}"

@mcp.tool()
async def scrape_github(username: str) -> dict:
    """Fetches GitHub stats for a given username."""
    async with httpx.AsyncClient(headers=HEADERS) as client:
        # Fetch user profile
        user_res = await client.get(f"{GITHUB_API_URL}/users/{username}")
        if user_res.status_code != 200:
            return {"error": f"User {username} not found"}
        user_data = user_res.json()

        # Fetch repos
        repos_res = await client.get(f"{GITHUB_API_URL}/users/{username}/repos?sort=stars&per_page=30")
        repos_data = repos_res.json() if repos_res.status_code == 200 else []

        # Process repos
        top_6_repos = []
        languages = []
        for repo in sorted(repos_data, key=lambda x: x.get("stargazers_count", 0), reverse=True)[:6]:
            top_6_repos.append({
                "name": repo.get("name"),
                "stars": repo.get("stargazers_count"),
                "language": repo.get("language"),
                "description": repo.get("description")
            })
            if repo.get("language"):
                languages.append(repo.get("language"))

        most_used_langs = [lang for lang, _ in Counter(languages).most_common(3)]

        return {
            "name": user_data.get("name") or username,
            "bio": user_data.get("bio"),
            "location": user_data.get("location"),
            "avatar_url": user_data.get("avatar_url"),
            "public_repos": user_data.get("public_repos"),
            "followers": user_data.get("followers"),
            "top_6_repos": top_6_repos,
            "most_used_languages": most_used_langs
        }

@mcp.tool()
async def analyze_profile(github_data: dict) -> dict:
    """Analyzes GitHub profile using Gemini to infer developer vibe and skills."""
    prompt = f"""
    Analyze this GitHub profile data and return a JSON object:
    {json.dumps(github_data)}

    Required fields:
    - developer_vibe: (1 sentence personality)
    - top_skills: (list of 3 skills)
    - fun_fact: (something clever inferred from repos)
    - card_theme: (one of: "hacker", "builder", "researcher", "designer", "open-source-hero")
    """

    try:
        response = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
        return json.loads(response.text)
    except Exception as exc:
        analysis = fallback_analysis(github_data)
        error_text = str(exc)
        if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text or "quota" in error_text.lower():
            analysis["warning"] = "Gemini quota was exhausted, so this card used a local fallback analysis."
        else:
            analysis["warning"] = "Gemini analysis failed, so this card used a local fallback analysis."
        return analysis


def fallback_analysis(github_data: dict) -> dict:
    """Build a useful profile summary without spending a Gemini request."""
    languages = [lang for lang in github_data.get("most_used_languages", []) if lang]
    repos = github_data.get("top_6_repos", [])
    top_repo = repos[0] if repos else {}
    skills = languages[:3]

    for skill in ["Open source", "Project design", "Developer tooling"]:
        if len(skills) >= 3:
            break
        if skill not in skills:
            skills.append(skill)

    primary_language = languages[0] if languages else "software"
    theme = "builder"
    language_set = set(languages)
    if language_set & {"C", "C++", "Rust", "Go", "Shell"}:
        theme = "hacker"
    elif language_set & {"HTML", "CSS", "JavaScript", "TypeScript"}:
        theme = "designer"
    elif language_set & {"Python", "Jupyter Notebook", "Julia", "R"}:
        theme = "researcher"
    if github_data.get("followers", 0) >= 1000:
        theme = "open-source-hero"

    name = github_data.get("name") or "This developer"
    repo_name = top_repo.get("name")

    return {
        "developer_vibe": f"{name} looks like a practical {primary_language} developer with a public track record of shipping code.",
        "top_skills": skills,
        "fun_fact": f"Their standout repository is {repo_name}." if repo_name else "Their public profile shows a broad mix of developer activity.",
        "card_theme": theme,
    }

@mcp.tool()
async def generate_card_html(username: str, github_data: dict, analysis: dict) -> str:
    """Generates a beautiful self-contained HTML dev card."""
    theme_colors = {
        "hacker": {"bg": "#0a0a0a", "text": "#00ff41", "accent": "#008f11"},
        "builder": {"bg": "#f4f4f4", "text": "#333", "accent": "#007bff"},
        "researcher": {"bg": "#fff", "text": "#2c3e50", "accent": "#e67e22"},
        "designer": {"bg": "#fff5f5", "text": "#d53f8c", "accent": "#ed64a6"},
        "open-source-hero": {"bg": "#f0f9ff", "text": "#0366d6", "accent": "#2ea44f"}
    }
    
    theme = analysis.get("card_theme", "builder")
    colors = theme_colors.get(theme, theme_colors["builder"])

    skills_html = "".join([f'<span class="badge" style="background:{colors["accent"]}">{skill}</span>' for skill in analysis.get("top_skills", [])])
    
    repos_html = "".join([
        f'<div class="repo"><strong>{r["name"]}</strong> * {r["stars"]} - {r["language"]}</div>'
        for r in github_data.get("top_6_repos", [])[:3]
    ])

    html = f"""
    <div class="github-card" style="background:{colors["bg"]}; color:{colors["text"]}; border: 2px solid {colors["accent"]}; border-radius: 15px; padding: 20px; font-family: sans-serif; max-width: 400px; box-shadow: 0 10px 20px rgba(0,0,0,0.2);">
        <div style="display:flex; align-items:center; margin-bottom:15px;">
            <img src="{github_data.get('avatar_url')}" style="width:70px; height:70px; border-radius:50%; margin-right:15px; border: 2px solid {colors['accent']};">
            <div>
                <h2 style="margin:0;">{github_data.get('name')}</h2>
                <p style="margin:5px 0; font-size:0.9em; opacity:0.8;">@{username}</p>
            </div>
        </div>
        <p style="font-style:italic; margin-bottom:15px;">"{analysis.get('developer_vibe')}"</p>
        <div class="skills" style="margin-bottom:15px;">{skills_html}</div>
        <div style="display:flex; justify-content:space-between; margin-bottom:15px; font-size:0.9em;">
            <span>Repos: {github_data.get('public_repos')}</span>
            <span>Followers: {github_data.get('followers')}</span>
        </div>
        <div class="repos" style="background:rgba(255,255,255,0.05); padding:10px; border-radius:8px;">
            <h4 style="margin-top:0; border-bottom:1px solid {colors['accent']}">Top Repos</h4>
            {repos_html}
        </div>
        <p style="font-size:0.8em; margin-top:15px; opacity:0.7;">Fun fact: {analysis.get('fun_fact')}</p>
        <style>
            .badge {{ display:inline-block; padding:3px 8px; border-radius:12px; font-size:0.75em; color:white; margin-right:5px; }}
            .repo {{ font-size:0.85em; margin-bottom:5px; }}
        </style>
    </div>
    """
    return html

@mcp.tool()
async def save_card(username: str, html: str) -> str:
    """Saves the HTML card and returns the path."""
    os.makedirs("static/cards", exist_ok=True)
    file_path = f"static/cards/{username}.html"
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)
    return f"/static/cards/{username}.html"

if __name__ == "__main__":
    mcp.run()
