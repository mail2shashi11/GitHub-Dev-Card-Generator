# GitHub Dev Card Generator

An easy-to-use web app that takes any GitHub username and instantly generates a personalized "Developer Card". The app acts as a resume builder for developers by automatically reading their public GitHub activity, summarizing their top skills, highlighting their best projects, and creating a beautiful, shareable profile card. 

This project uses a **FastAPI** backend to scrape and analyze GitHub data using Google's Gemini AI, and a stunning **Vanilla JS/HTML/CSS** frontend to display the generated profile card.

## 🚀 Live Demo

- **Frontend Application**: [https://adk-frontend-241520165647.us-central1.run.app](https://adk-frontend-241520165647.us-central1.run.app)
- **Backend API**: [https://adk-backend-241520165647.us-central1.run.app](https://adk-backend-241520165647.us-central1.run.app) (Check `/docs` for Swagger UI)

---

## 🛠️ Tech Stack

- **Frontend**: Vanilla JS, HTML, CSS (Served by NGINX)
- **Backend**: Python 3.12, FastAPI, Uvicorn, BeautifulSoup4
- **AI Integration**: Google Gemini 2.0 Flash Lite (`google-genai`)
- **Deployment**: Docker, Google Cloud Run

---

## 💻 Local Development

You can run the entire application locally using Docker Compose.

### Prerequisites
- [Docker & Docker Compose](https://www.docker.com/)

### Environment Variables
Create a `.env` file in the `backend/` directory by copying the `.env.example` file. 
You will need to provide the following keys:

| Variable | Description |
|---|---|
| `GOOGLE_API_KEY` | Your Google Gemini API Key (Create one at [Google AI Studio](https://aistudio.google.com/)) |
| `GITHUB_TOKEN` | (Optional) GitHub Personal Access Token to prevent rate limiting |
| `ALLOWED_ORIGINS` | `*` for local dev, or the specific frontend URL for production |
| `GEMINI_MODEL` | Defaults to `gemini-2.0-flash-lite` |

### Running the App
From the root of the project, run:
```bash
docker compose up -d --build
```
- The frontend will be available at: `http://localhost:80`
- The backend API will be available at: `http://localhost:8080`

---

## ☁️ Deployment (Google Cloud Run)

This project is configured to be deployed as two separate serverless containers on **Google Cloud Run**.

### 1. Deploy the Backend
From the `backend/` directory, run the following command (replace variables with your actual keys):
```bash
gcloud run deploy adk-backend \
  --source . \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_API_KEY=YOUR_KEY,GITHUB_TOKEN=YOUR_TOKEN,ALLOWED_ORIGINS=*,GEMINI_MODEL=gemini-2.0-flash-lite"
```
After deployment, **copy the generated Service URL**.

### 2. Deploy the Frontend
From the `frontend/` directory, run the following command, passing the backend URL you just generated:
```bash
gcloud run deploy adk-frontend \
  --source . \
  --allow-unauthenticated \
  --port=80 \
  --set-env-vars="BACKEND_URL=https://your-backend-url.run.app"
```

### 3. Secure Backend CORS (Production Hardening)
Once the frontend is deployed, copy its Service URL. Go back to your backend and redeploy it to restrict access to only your frontend:
```bash
gcloud run deploy adk-backend \
  --source . \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_API_KEY=YOUR_KEY,GITHUB_TOKEN=YOUR_TOKEN,ALLOWED_ORIGINS=https://your-frontend-url.run.app,GEMINI_MODEL=gemini-2.0-flash-lite"
```

---

## ⚠️ Important Security Notes
- **Never commit your `.env` file to version control.** It is already listed in `.gitignore` and `.dockerignore`.
- When deploying to production, do not hardcode secrets into Dockerfiles or code. Use environment variables (via `--set-env-vars` or Google Secret Manager).
