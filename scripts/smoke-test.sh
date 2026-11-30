#!/usr/bin/env bash
set -euo pipefail

BASE="http://localhost:3000"

echo "[1/5] Building and starting TalkTrolley..."
docker compose up -d --build

echo "[2/5] Waiting for the app..."
ready=0
for _ in $(seq 1 50); do
  if curl -fsS "$BASE/" -o /tmp/talk-trolley-index.html; then
    if grep -q "TalkTrolley" /tmp/talk-trolley-index.html; then ready=1; break; fi
  fi
  sleep 2
done
if [[ "$ready" -ne 1 ]]; then echo "Frontend did not return the TalkTrolley page." >&2; exit 1; fi

echo "[3/5] Checking compiled assets..."
js_path=$(grep -oE 'src="[^"]+\.js"' /tmp/talk-trolley-index.html | head -1 | cut -d'"' -f2)
[[ -n "$js_path" ]] || { echo "No JavaScript bundle found." >&2; exit 1; }
curl -fsS "$BASE$js_path" -o /tmp/talk-trolley-app.js
grep -q "Tap to talk" /tmp/talk-trolley-app.js || { echo "TalkTrolley UI text not found in the JS bundle." >&2; exit 1; }

echo "[4/5] Checking the API..."
curl -fsS "$BASE/api/health" | python -c 'import json,sys; d=json.load(sys.stdin); assert d["status"]=="ok" and d["data_source"]=="simulated"'

echo "[5/5] Exercising the complete backend flow..."
python - <<'PY'
import json, urllib.request, uuid
base = "http://localhost:3000"
sid = str(uuid.uuid4())
def request(path, data=None):
    body = None if data is None else json.dumps(data).encode()
    req = urllib.request.Request(base + path, data=body, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.load(response)
added = request("/api/converse", {"session_id":sid,"transcript":"2 litre doodh, ek bread, 10 eggs, tomato 1 kilo beku","language":"auto"})
assert len(added["list"]) == 4, added
comparison = request(f"/api/compare/{sid}", {})
assert len(comparison["platforms"]) == 2 and comparison["source"] == "simulated", comparison
chosen = request("/api/converse", {"session_id":sid,"transcript":f"go with {comparison['recommended_platform']}","language":"en"})
assert chosen["state"] == "awaiting_confirmation", chosen
confirmed = request("/api/converse", {"session_id":sid,"transcript":"yes, continue","language":"en"})
assert confirmed["state"] == "handoff_ready" and "no order was placed" in confirmed["assistant_message"].lower(), confirmed
print("Backend conversation, comparison and explicit approval flow passed.")
PY

echo "PASS: UI assets, API, Kanglish parsing, comparison and approval flow."
echo "Open $BASE. Containers remain running; stop with 'docker compose down'."
