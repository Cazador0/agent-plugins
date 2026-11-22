#!/usr/bin/env bash
set -euo pipefail

echo "[chrome-adk] Installing Python dependencies (Claude Agent SDK, Playwright, BeautifulSoup, html2text)..."
python3 -m pip install --upgrade pip
python3 -m pip install -e adk/agent-sdk

echo "[chrome-adk] Installing Playwright Chromium/Chrome browser runtime..."
python3 -m playwright install chromium

if command -v npm >/dev/null 2>&1; then
  echo "[chrome-adk] Installing Chrome DevTools MCP CLI globally (optional)..."
  npm install -g chrome-devtools-mcp@latest || echo "[warn] Skipping global npm install (check npm permissions); npx will still work."
else
  echo "[warn] Node.js / npm not found. Install Node.js 20+ to use chrome-devtools-mcp and @playwright/mcp."
fi

echo "[chrome-adk] Setup complete. Next steps:"
echo "  1. Copy adk/agent-sdk/.env.example -> .env and set ANTHROPIC_API_KEY"
echo "  2. Run: python3 adk/scripts/scrape_docs.py --start-url https://code.claude.com/docs/en/overview --llms-txt https://code.claude.com/docs/llms.txt"
