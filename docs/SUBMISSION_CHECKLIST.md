# Round 2 code submission checklist

This repository is prepared for a one-command Docker start. Complete the account- and team-dependent steps below before submission.

## Verified in this repository

- [x] Root `docker-compose.yml` builds the backend and frontend.
- [x] Frontend is exposed on host port `3000` (`3000:80`) and serves the React app through nginx.
- [x] Backend health API is available through `http://localhost:3000/api/health`.
- [x] No `.env` file or API key is required for startup.
- [x] `.env.example` documents the optional SQLite path and optional LLM placeholders.
- [x] Rule-based parser is the default; retailer data is clearly simulated.
- [x] Backend test suite contains 13 tests and passes in the project validation environment.
- [x] `scripts/smoke-test.ps1` checks the UI response, JavaScript bundle, API, grocery parsing, comparison, retailer choice and explicit confirmation.
- [x] GitHub Actions workflow tests the backend, builds the frontend and builds Docker services.

## Must be completed by the submitting team

- [ ] Review, understand and make the team's own meaningful code contributions. Keep an accurate record in `HACKATHON_WORK_LOG_TEMPLATE.md`; do not claim AI-generated work as entirely self-written.
- [ ] Create a GitHub repository and set its visibility to **Public**.
- [ ] Push this repository's contents to the public GitHub repository.
- [ ] Ask someone outside the development machine to clone the public repository and run `docker compose up --build`.
- [ ] Confirm the main screen renders in a browser at `http://localhost:3000`.

## Fresh-clone commands

```powershell
git clone https://github.com/<your-account>/talk-trolley.git
cd talk-trolley
docker compose up --build
```

Open `http://localhost:3000`. No `.env` file is needed.
