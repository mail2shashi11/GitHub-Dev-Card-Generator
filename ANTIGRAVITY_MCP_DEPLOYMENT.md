# Deploy Via AntiGravity MCP

AntiGravity is the MCP client/IDE. It does not host apps by itself.
To deploy "via AntiGravity MCP", AntiGravity must have a deployment MCP server enabled, such as AppDeploy, Firebase, Render/Vercel provider MCP, or another server required by your course.

## 1. Confirm The MCP Server

In AntiGravity:

1. Open the project folder:

```txt
C:\Users\Shash\Desktop\ADK_GFG_Project
```

2. Open the MCP server manager.
3. Confirm the deployment MCP server is enabled.

If your assignment mentions a specific one, use that exact MCP server.

Common wording you might see:

```txt
@mcp:AppDeploy
@mcp:Firebase
@mcp:Vercel
@mcp:Render
```

If no deployment MCP server is installed, AntiGravity cannot deploy through MCP yet.

## 2. Safety Before Deployment

Do not deploy with old exposed keys.

Use only deployment environment variables/secrets:

```txt
GOOGLE_API_KEY=<new Gemini API key>
GITHUB_TOKEN=
ALLOWED_ORIGINS=<frontend deployed URL after frontend is live>
GEMINI_MODEL=gemini-2.0-flash-lite
```

`GITHUB_TOKEN` is optional. Leave it empty unless GitHub rate limits you.

## 3. Tell AntiGravity This Exact Prompt

Paste this into AntiGravity after the deployment MCP server is enabled:

```txt
Deploy this Dockerized project using the configured deployment MCP server.

Project root:
C:\Users\Shash\Desktop\ADK_GFG_Project

Requirements:
- Do not upload or commit backend/.env.
- Use the Docker setup already present in the repo.
- Deploy the backend from backend/Dockerfile.
- Deploy the frontend from frontend/Dockerfile.
- Set backend environment variables:
  GOOGLE_API_KEY=<ask me for the new key securely>
  GEMINI_MODEL=gemini-2.0-flash-lite
  GITHUB_TOKEN=
- After frontend deployment, update backend ALLOWED_ORIGINS to the final frontend URL.
- Verify:
  /health returns {"status":"healthy"}
  frontend loads successfully
  POST /generate works for username "torvalds"
- Show me the final frontend URL and backend URL.
```

If your MCP server supports direct mentions, append its mention, for example:

```txt
@mcp:AppDeploy
```

## 4. What Success Looks Like

You should receive:

```txt
Frontend URL: https://...
Backend URL: https://...
Health check: passed
Generate test: passed
```

## 5. If AntiGravity Asks For Secrets

Only paste the new Gemini key into AntiGravity if the MCP server is storing it as a deployment secret/environment variable.

Never ask it to write the key into:

```txt
backend/.env
Dockerfile
frontend/index.html
docker-compose.yml
```

## 6. If It Fails

Copy the exact AntiGravity MCP error and check:

1. Is the deployment MCP server enabled?
2. Did Docker build succeed?
3. Is `GOOGLE_API_KEY` set as a secret?
4. Is the backend health check path `/health`?
5. Is frontend `BACKEND_URL` set to the deployed backend URL, or blank when using nginx proxy?
6. Is backend `ALLOWED_ORIGINS` set to the deployed frontend URL?
