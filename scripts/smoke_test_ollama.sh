#!/usr/bin/env bash
set -euo pipefail

OLLAMA_BASE_URL="${OLLAMA_BASE_URL:-http://localhost:11434}"
OLLAMA_MODEL="${OLLAMA_MODEL:-gemma4:e4b}"

echo "Checking Ollama API at: ${OLLAMA_BASE_URL}"
echo "Using model: ${OLLAMA_MODEL}"

echo
echo "1. Checking available models..."
curl -fsS "${OLLAMA_BASE_URL}/api/tags" >/dev/null
echo "Ollama API is reachable."

echo
echo "2. Running help desk triage classification test..."

RESPONSE="$(
  curl -fsS "${OLLAMA_BASE_URL}/api/generate" \
    -H "Content-Type: application/json" \
    -d "{
      \"model\": \"${OLLAMA_MODEL}\",
      \"prompt\": \"Return only one label. Labels: billing, technical_support, account_access, bug_report, general. Message: I cannot log in to my account after resetting my password.\",
      \"stream\": false
    }"
)"

CLASSIFICATION="$(
  python3 -c '
import json
import sys

payload = json.load(sys.stdin)
print(payload.get("response", "").strip().lower())
' <<< "${RESPONSE}"
)"

echo "Model classification: ${CLASSIFICATION}"

if [[ "${CLASSIFICATION}" != "account_access" ]]; then
  echo "Unexpected classification. Expected: account_access"
  exit 1
fi

echo
echo "Ollama smoke test passed."
