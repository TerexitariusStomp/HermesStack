# Hermes Overseer Stack (Single-Host, Docker)

This repo bootstraps a production-ready stack with Hermes as the dominant orchestrator, plus OpenClaw, ElizaOS, and DeerFlow on a single Ubuntu host.

## What You Get

- Docker Compose stack for Hermes Overseer + Worker
- OpenClaw Gateway configured as a relay
- ElizaOS with Postgres (pgvector)
- DeerFlow production services (nginx + gateway + langgraph + frontend)
- DeerFlow MCP adapter (stdio) for Hermes
- Systemd units
- Secrets + backup scripts
- TLS reverse proxy profile via Caddy

## Quick Start

1. Bootstrap folders and base configs:

```bash
./scripts/bootstrap.sh
```

2. Generate secrets (OpenClaw gateway token + DeerFlow auth secret):

```bash
./scripts/generate-secrets.sh
```

3. Edit `.env` and fill in API keys.

4. Start the stack:

```bash
docker compose up -d
```

Optional profiles:

```bash
docker compose --profile mcp up -d   # Hermes MCP server

docker compose --profile acp up -d   # Hermes ACP server

docker compose --profile edge up -d  # Caddy TLS reverse proxy

docker compose --profile monitoring up -d  # Prometheus + Grafana
```

## Architecture Notes

- Hermes Overseer runs `hermes gateway start`.
- Hermes Worker runs `hermes -p worker gateway start` and uses a separate profile in the shared Hermes home.
- DeerFlow is wired through the MCP adapter at `services/deerflow-mcp/deerflow_mcp.py`.
- OpenClaw loads the Eliza adapter from `vendor/openclaw-adapter` via `plugins.load.paths`.

## Paths

- Hermes home: `data/hermes`
- OpenClaw state: `data/openclaw`
- OpenClaw workspace: `config/openclaw/workspace`
- DeerFlow state: `data/deer-flow`
- Eliza Postgres: `data/eliza-postgres`

## Systemd

Install units:

```bash
sudo cp systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable hermes-stack.service
sudo systemctl start hermes-stack.service
```

Per-service units are also available (see `systemd/`).

## Security & Hardening

Recommended:

- Ensure `.env` is `chmod 600`.
- Restrict SSH access and use firewall rules (UFW).
- Run the `edge` profile and terminate TLS with Caddy.
- Use separate API keys for the Worker model.
- Avoid storing private keys inside Hermes; use ElizaOS for on-chain signing.

## OpenClaw Adapter Build

The adapter is TypeScript and needs a build:

```bash
cd vendor/openclaw-adapter
npm install
npm run build
```

If you skip this, OpenClaw will not load the adapter.

## Known Gaps

- Eliza MCP endpoint is assumed at `http://eliza:3000/mcp`. If your Eliza build does not expose MCP, add a bridge or route through OpenClaw.
- DeerFlow MCP here is a minimal adapter for async tasks. It can be expanded to cover more APIs.

## Ports

- Hermes gateway: 18789 (internal to stack)
- OpenClaw gateway: 18789
- OpenClaw bridge: 18790
- Eliza: 3000
- DeerFlow: 2026
