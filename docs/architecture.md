# Architecture Notes

TalkTrolley uses a React/Vite single-page frontend served by nginx. nginx forwards `/api/*` requests to FastAPI. The backend keeps session lists and a seeded catalogue in SQLite.

The parser is deliberately rule-based and local-first so the demo does not depend on an external model key or network inference. The optional LLM extraction layer remains a future extension; an LLM must only classify/structure user intent and must never fabricate retailer prices, stock or ETAs.

Retailer adapters implement a stable quote interface, but both current adapters are simulators. Their outputs carry `source: simulated`. The comparator calculates a whole-basket estimate from pack-size options and adds fees before selecting a recommendation.

The final confirmation is a user-approved handoff summary only. It does not imply that a real cart exists or that an order or payment occurred.
