# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Project

**log-analyzer-agent** — A web application for ingesting, searching, and analyzing application logs using AI-powered insights.

## Stack

- **Frontend:** Vue 3 + Vite (in `frontend/`)
- **Backend:** Azure Functions Python (in `api/`)
- **Database:** Azure SQL
- **AI:** Azure OpenAI
- **Hosting:** Azure Static Web Apps

## Commands

> Fill in once the project is scaffolded.

```bash
# Install frontend dependencies
# cd frontend && npm install

# Run frontend dev server
# cd frontend && npm run dev

# Run Azure Functions locally
# cd api && func start

# Run tests
# TBD
```

## Architecture

_To be documented as the project grows._

## Key Files

| Path | Purpose |
|------|---------|
| `frontend/` | Vue 3 SPA |
| `api/` | Azure Functions (Python) |
| `api/local.settings.json` | Local secrets — never commit |

## Notes

- `api/local.settings.json` is in `.gitignore` and must never be committed — it contains connection strings and API keys.
- Use `AZURE_` prefixed environment variables in production via Azure App Settings.
