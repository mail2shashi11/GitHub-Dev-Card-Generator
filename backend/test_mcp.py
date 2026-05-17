import asyncio
import json
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

async def main():
    username = "torvalds"
    print(f"--- Testing end-to-end for user: {username} ---")

    # 1. Scrape GitHub
    print("Step 1: Scraping GitHub...")
    try:
        github_data = await scrape_github(username)
        if "error" in github_data:
            print(f"FAILED: {github_data['error']}")
            return
        print("SUCCESS: Data fetched.")
    except Exception as e:
        print(f"FAILED: scrape_github crashed: {e}")
        return

    # 2. Analyze Profile
    print("Step 2: Analyzing profile with Gemini...")
    try:
        analysis = await analyze_profile(github_data)
        print("SUCCESS: Analysis complete.")
        print(f"  > Theme: {analysis.get('card_theme')}")
        print(f"  > Vibe: {analysis.get('developer_vibe')}")
    except Exception as e:
        print(f"FAILED: analyze_profile crashed: {e}")
        return

    # 3. Generate HTML
    print("Step 3: Generating HTML card...")
    try:
        html = await generate_card_html(username, github_data, analysis)
        print("SUCCESS: HTML generated.")
    except Exception as e:
        print(f"FAILED: generate_card_html crashed: {e}")
        return

    # 4. Save Card
    print("Step 4: Saving card...")
    try:
        path = await save_card(username, html)
        print(f"SUCCESS: Card saved at {path}")
    except Exception as e:
        print(f"FAILED: save_card crashed: {e}")
        return

    print("\n--- All tests passed! ---")

if __name__ == "__main__":
    asyncio.run(main())
