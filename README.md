# TalkTrolley

**Your Voice. Your Basket. Your Choice.**

TalkTrolley is a voice-first grocery shopping prototype for Indian users. A user can speak or type a natural, code-mixed request, build and correct a grocery list, compare complete baskets across two simulated quick-commerce retailers, and approve a handoff summary.

The nine-slide Round 2 pitch deck is included in `docs/TalkTrolley_Pitch_Deck.pdf`; an editable PowerPoint source is included beside it.

> **Prototype honesty:** Zepto and Swiggy Instamart prices, stock, fees and delivery estimates in this repository are simulated demonstration data. The app does not connect to live retailer APIs, create a real cart, place an order or take payment.

## Start the app (one command)

### Requirements

- Docker Desktop installed and running (Windows, macOS or Linux).
- Docker Compose v2 or later (included with current Docker Desktop).
- A browser.

### Run

Open PowerShell or a terminal in the repository root—the folder containing `docker-compose.yml`—and run:

```powershell
docker compose up --build
```

Wait until the backend reports healthy and nginx reports that it is ready. Then open:

**http://localhost:3000**

The frontend container maps host port **3000** to nginx port **80** (`3000:80`). This is the URL a reviewer can open after starting the stack. The FastAPI service is also mapped to port `8000` for local API inspection.

No `.env` file, LLM key, OpenAI key, Google key or other secret is required to start the app. The rule-based parser is the default and works offline after the Docker images have been built.

### Stop the app

Press `Ctrl+C` in the foreground terminal. If you started it in detached mode, use:

```powershell
docker compose down
```

To remove the local SQLite data volume as well:

```powershell
docker compose down -v
```

## Try the demo

1. Open `http://localhost:3000`.
2. Choose English, Hindi or Kannada for browser speech recognition, or use the typed input. Browser speech support varies; typed input is always available.
3. Add a mixed-language grocery request:

   `2 litre doodh, ek bread, 10 eggs, tomato 1 kilo beku`

4. Try a correction:

   `make milk three litres`

5. Remove an item:

   `remove bread`

6. Click **Compare basket** or type `compare my basket`.
7. Review both simulated whole-basket quotes, including item prices, fees, missing products and estimated delivery windows.
8. Choose a retailer and explicitly approve the handoff.
9. The handoff summary states that no cart, order or payment was created.

The demo phrases under the composer can also be clicked, so the main workflow does not depend on microphone permissions.

## Features in this prototype

- React + Vite interface with an animated voice orb and five states: idle, listening, processing, speaking and confirming.
- Static loading fallback and React error boundary so frontend startup/render errors show visible diagnostics instead of an unexplained blank page.
- Browser speech recognition and speech synthesis through the Web Speech APIs where supported.
- Typed input and tappable demo phrases as reliable fallbacks.
- Rule-based intents for adding, removing, updating, comparing, choosing and confirming.
- Curated English, Hindi, Hinglish, Kannada and Kanglish grocery aliases.
- Quantity and unit normalization for common weights, volumes, pieces, packets and dozens.
- SQLite-backed session lists.
- A 60-SKU simulated catalogue covering common grocery categories.
- Pack-size-aware matching and whole-basket comparison.
- Simulated Zepto and Swiggy Instamart adapters with explicit data-source labels.
- Explicit approval state before the handoff summary.
- FastAPI endpoints, backend tests, Docker Compose and nginx reverse proxy.

## Technology and dependency fallback

| Part | Technology | Fallback / limitation |
|---|---|---|
| Web interface | React 18, Vite 5, nginx | The production UI is built into static files and served by nginx. |
| API | Python 3.12, FastAPI | Runs locally in the backend container. |
| Conversation parsing | Local deterministic rule parser and lexicon | Does not need an external model or API key. Unknown phrases may not parse correctly. |
| Voice input/output | Browser Web Speech APIs | If speech is unsupported or permission is denied, the user can type and use demo phrases. |
| Session persistence | SQLite in a Docker named volume | No external database service is needed for the prototype. |
| Retailer comparison | Local simulated catalogue and adapters | No live inventory/pricing integrations are claimed. |

An optional LLM integration is not connected in this build. Do not add a real API key to the public repository. If an optional provider is added later, keep its secret in a local `.env` file and commit only the placeholder `.env.example`.

## Configuration

The app starts without `.env`. `.env.example` documents the optional SQLite path and optional LLM variables. To customize local configuration:

```powershell
Copy-Item .env.example .env
```

Leave the optional LLM values blank to use the local parser. Never commit `.env` or real API keys.

## Tests and verification

Run backend tests in Docker:

```powershell
docker compose run --rm backend pytest -q
```

Run the full Windows smoke test (PowerShell, from the repository root):

```powershell
.\scripts\smoke-test.ps1
```

The smoke test builds the stack and checks that the app HTML, compiled JavaScript and CSS are served, verifies `/api/health` through nginx, and exercises add → compare → choose → explicit confirmation.

The backend test suite can also be run locally with Python 3.12:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health, demo mode and simulated-data disclosure |
| POST | `/api/converse` | Parse transcript and update session state |
| GET | `/api/list/{session_id}` | Read a session grocery list |
| POST | `/api/list/{session_id}/items` | Add, update or remove an item directly |
| GET | `/api/search?q=milk` | Search the simulated product catalogue |
| POST | `/api/compare/{session_id}` | Compare the full basket |
| POST | `/api/checkout/confirm` | Confirm or cancel the demo handoff; no order is placed |

Example conversation request:

```json
{
  "session_id": "demo-session-1",
  "transcript": "2 litre doodh, ek bread, 10 eggs, tomato 1 kilo beku",
  "language": "auto"
}
```

API documentation is available at **http://localhost:8000/docs** while the Docker stack is running.

## Project structure

```text
TalkTrolley/
├── .github/workflows/ci.yml
├── backend/
│   ├── app/
│   │   ├── adapters/
│   │   ├── data/catalogue.json
│   │   ├── nlu/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── db.py
│   │   ├── main.py
│   │   └── models.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── styles/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docs/
│   ├── TalkTrolley_Pitch_Deck.pdf
│   ├── TalkTrolley_Pitch_Deck.pptx
│   └── project notes, demo guide and checklists
├── scripts/
├── .env.example
├── docker-compose.yml
└── README.md
```

## Publish this repository on GitHub

1. Create a new repository on GitHub named `talk-trolley` and set it to **Public**. Do not initialize it with a README or license because this folder already contains both.
2. Open a terminal in this project folder and run:

```powershell
git init
git add .
git commit -m "Build TalkTrolley Round 2 prototype"
git branch -M main
git remote add origin https://github.com/<your-github-username>/talk-trolley.git
git push -u origin main
```

3. Replace `<your-github-username>` with your GitHub username. Check the repository page in a signed-out/private browser window to confirm it is public.
4. Ask a friend or teammate to clone the public repository and run the one-command Docker start below. Do not rely only on your existing Docker cache.

```powershell
git clone https://github.com/<your-github-username>/talk-trolley.git
cd talk-trolley
docker compose up --build
```

## Team authorship and work log

The Round 2 instructions require meaningful code written by the team during the hackathon. Review and understand every submitted module, make your team's own meaningful implementation changes, and record actual contributions in `docs/HACKATHON_WORK_LOG_TEMPLATE.md`. A line count by itself does not establish authorship. Do not claim AI-assisted code as entirely self-written.

## Project status and scope boundary

This is a hackathon prototype, not a production shopping agent. Real retailer APIs, live cart creation, discounts, delivery slots, user accounts, address storage and payments are out of scope. Speech recognition accuracy depends on the browser, operating system, microphone and selected language.
