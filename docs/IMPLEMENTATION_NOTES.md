# Implementation notes

This repository contains the Round 2 working prototype. Unlike the initial Stage 1 scaffold, the current build includes the backend grocery workflow and a connected frontend.

## Implemented in this build

- React/Vite UI with a five-state voice orb, typed input, tappable demo phrases, browser speech APIs where supported, grocery-list editing, comparison cards and a confirmation handoff sheet.
- FastAPI service with health, conversation, list, search, compare and checkout-confirmation routes.
- Local deterministic parser and curated multilingual lexicon.
- Quantity/unit normalization and fuzzy catalogue matching.
- SQLite session persistence and a seeded simulated product catalogue.
- Separate Zepto and Swiggy Instamart simulator adapters and whole-basket comparison.
- Explicit labels that retailer data is simulated and that no cart, order or payment is created.
- Docker Compose, nginx reverse proxy, backend tests and Windows smoke test.

## Known limitations

- There is no connected LLM provider. The parser is rule-based and unknown phrases may not be understood. No API key is needed.
- Speech recognition support and accuracy vary by browser, device and language. Typed input and tappable phrases are the fallback.
- Retailer prices, stock, fees and ETAs are simulated. No live Zepto or Swiggy Instamart consumer APIs are connected.
- The approval step is a demo handoff summary only. It does not create a cart, place an order, or process payment.

## Frontend diagnostics

The initial HTML provides a visible loading fallback, and the React root is wrapped in an error boundary. If an unexpected component render error occurs, the browser shows a technical message and reload action instead of a silent blank screen.
