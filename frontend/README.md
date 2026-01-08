# Frontend UI

React + Vite UI for the AI Microservices Platform. The frontend talks to the gateway at `http://localhost:8080` and always includes the `x-api-key` header.

## Run locally (PowerShell)
```
cd C:\Users\krish\Downloads\DEVOPS\frontend
npm install
npm run dev
```

Optional:
```
npm run build
npm run preview
```

## API key
The API key is read from `VITE_API_KEY` and defaults to `devkey`. Update `frontend/.env.example` and/or create a local `.env` file if needed.

## CORS and dev proxy
Browsers may block direct calls to `http://localhost:8080` due to CORS. The Vite dev server forwards requests from `/api/*` to `VITE_API_BASE`. The UI calls `/api` by default in dev, so no backend changes are required.

## Troubleshooting
- `401 Invalid API key`: Check `VITE_API_KEY` and make sure the gateway uses the same value.
- `422 Validation failed`: Ensure the request body matches the schema (NLP text, reco fields, or vision payload).
- `503 readyz connect error`: Backend services may still be starting; check `docker compose ps`.
