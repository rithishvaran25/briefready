# BriefReady — Team TITAN

AI-assisted project requirement analysis and brief generation. Built for Meet & Hack by We Code Coders.

## What's included

- `app.py` — FastAPI server and secure server-side Anthropic API call
- `prompt.txt` — requirement-analysis system prompt
- `static/index.html` — responsive frontend
- `render.yaml` — Render deployment blueprint
- `.env.example` — local environment-variable template

## Deploy publicly on Render

1. Sign in to [GitHub](https://github.com/) and create a **Public** repository named `briefready`.
2. Upload all files and folders from this project. Keep the `static` folder; do not upload a real `.env` file or API key.
3. Sign in to [Render](https://render.com/) and choose **New → Blueprint**.
4. Connect the public `briefready` GitHub repository and deploy the Blueprint. Render reads `render.yaml` and creates the web service.
5. In the Render service's **Environment** settings, add `LLM_API_KEY` with your Anthropic API key. Save and redeploy if required.
6. Wait for the service to finish deploying. Open `https://YOUR-SERVICE.onrender.com/api/health` and confirm it returns `ok: true` and `ai_configured: true`.
7. Open the main `https://YOUR-SERVICE.onrender.com` address in a private/incognito window. Test a new analysis, client reply, scope check, and PDF export.
8. Submit only the public main website URL—not the GitHub repository URL.

**Important:** The Anthropic API key is not included in this ZIP. Add it only as the `LLM_API_KEY` environment variable in Render. Never place it in `static/index.html`, GitHub, or a screenshot. Anthropic API usage may incur charges; set a usage/spend limit in your Anthropic account.

## Local run

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set LLM_API_KEY to your own key
uvicorn app:app --reload
```

Open `http://localhost:8000`.

## Notes and limitations

- Projects are saved in the current browser's local storage. They do not sync across devices or browsers and may be lost if browser data is cleared.
- The AI analysis, client-reply analysis, and scope comparison require a valid Anthropic API key and may incur API charges.
- The readiness score, evidence checks, checklist, and version comparison are rule-based features; review all AI-generated output before relying on it.
- The free Render service may sleep while idle, so its first request after inactivity can take longer.
- `DAILY_LIMIT` is a simple in-process demo safeguard, not production-grade abuse protection. For a larger public launch, add persistent per-user rate limiting and authentication.
## 🚀 Live Demo
Try BRIEFREADY online:
https://briefready-dkze.onrender.com/
## Technology Stack
- Python
- FastAPI
- HTML, CSS and JavaScript
- Anthropic API
## Team TITAN
Team Leader: RITHISHVARAN M
Event: Meet & Hack by We Code Coders
