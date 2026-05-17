# Beginner Deployment Guide

This guide uses Render because it can deploy Dockerfiles from GitHub with a simple dashboard.

## 0. Safety First

Your old keys were exposed during local debugging. Do not deploy with them.

Do this before deployment:

1. Delete/revoke the old Google Gemini API key.
2. Delete/revoke the old GitHub token.
3. Create only a new Google Gemini API key for now.
4. Do not create a new GitHub token unless you later hit GitHub rate limits.

The app works without `GITHUB_TOKEN` for public GitHub profiles.

## 1. Create A New Gemini API Key

1. Open Google AI Studio: https://aistudio.google.com/api-keys
2. Click `Create API key`.
3. Copy the new key once.
4. Keep it private. Do not paste it into code, GitHub, screenshots, or chat.

You will add it to Render as an environment variable named:

```txt
GOOGLE_API_KEY
```

## 2. Prepare The Project For GitHub

From the project root:

```powershell
cd C:\Users\Shash\Desktop\ADK_GFG_Project
git init
git add .
git status
```

Before committing, confirm `backend/.env` is NOT listed.

Then:

```powershell
git commit -m "Prepare Docker deployment"
```

Create a new GitHub repository, then connect it:

```powershell
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

## 3. Deploy Backend On Render

1. Open Render: https://dashboard.render.com
2. Click `New` -> `Web Service`.
3. Connect your GitHub repository.
4. Use these settings:

```txt
Name: github-dev-card-backend
Runtime: Docker
Root Directory: backend
Dockerfile Path: ./Dockerfile
```

5. Add environment variables:

```txt
GOOGLE_API_KEY=your_new_google_key
GEMINI_MODEL=gemini-2.0-flash-lite
PORT=8080
ALLOWED_ORIGINS=https://temporary-placeholder.com
```

6. Health Check Path:

```txt
/health
```

7. Deploy.
8. After it deploys, copy the backend URL. It will look like:

```txt
https://github-dev-card-backend.onrender.com
```

Test it in your browser:

```txt
https://github-dev-card-backend.onrender.com/health
```

Expected:

```json
{"status":"healthy"}
```

## 4. Deploy Frontend On Render

1. Click `New` -> `Web Service`.
2. Connect the same GitHub repository.
3. Use these settings:

```txt
Name: github-dev-card-frontend
Runtime: Docker
Root Directory: frontend
Dockerfile Path: ./Dockerfile
```

4. Add environment variables:

```txt
BACKEND_URL=https://github-dev-card-backend.onrender.com
PORT=80
```

Use your real backend URL from step 3.

5. Deploy.
6. After it deploys, copy the frontend URL. It will look like:

```txt
https://github-dev-card-frontend.onrender.com
```

## 5. Fix Backend CORS

Go back to the backend service on Render.

Update:

```txt
ALLOWED_ORIGINS=https://github-dev-card-frontend.onrender.com
```

Use your real frontend URL.

Redeploy/restart the backend.

## 6. Final Test

Open the frontend URL:

```txt
https://github-dev-card-frontend.onrender.com
```

Try:

```txt
torvalds
octocat
gaearon
```

If you see a quota message, the app should still generate a fallback card.

## 7. What Not To Do

Do not commit `backend/.env`.
Do not paste API keys into frontend code.
Do not put keys in `Dockerfile`.
Do not set `GITHUB_TOKEN` unless you really need it.
Do not deploy using the old exposed keys.

## Local Docker Command

For local testing only:

```powershell
docker compose up -d --build
```

Then open:

```txt
http://localhost
```
