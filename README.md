# TAMUhack 2026 vehicle discovery prototype

Legacy hackathon prototype exploring Toyota vehicle discovery with inventory data, semantic matching, consumer themes, and sentiment signals.

## Components

- `WebUI.html` and the frontend assets provide the vehicle explorer.
- `server.py` exposes search and optional Gemini-backed description routes.
- `app.py` contains the Reddit research and consumer-theme pipeline.
- The checked-in datasets and model artifacts preserve the hackathon snapshot.

## Local configuration

Create local environment variables from [`.env.example`](.env.example). Real credentials must never be committed.

```bash
cp .env.example .env
```

This repository is retained as a legacy prototype rather than a maintained application. Its scraped data, model artifacts, and one-file UI reflect the original event build and should be reviewed before reuse.

For current work, start at the [systems atlas](https://shreynath.github.io/).
