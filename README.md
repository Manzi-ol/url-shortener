# URL Shortener

> Flask-powered URL shortener with **click tracking** and a stats dashboard. Runs with zero external services.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)

---

## Features

- Shorten any URL to a 6-character code
- Automatic deduplication — same URL always returns the same short link
- Click counter — tracks how many times each link is visited
- `/stats` endpoint — see all links sorted by popularity
- Collision-safe code generation

---

## Quick Start

```bash
git clone https://github.com/Manzi-ol/url-shortener
cd url-shortener
pip install -r requirements.txt
python app.py
# → http://localhost:5000
```

---

## API Usage

```bash
# Shorten a URL
curl -X POST http://localhost:5000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://github.com/Manzi-ol"}'
# → {"short_url": "http://localhost:5000/aB3kP9", "code": "aB3kP9"}

# Visit the short URL (auto-redirects)
curl -L http://localhost:5000/aB3kP9

# View all stats
curl http://localhost:5000/stats
```

---

## Stats Response

```json
[
  {
    "code": "aB3kP9",
    "original": "https://github.com/Manzi-ol",
    "clicks": 42,
    "created": "2026-04-20T18:00:00"
  }
]
```

---

## Tech Stack

- **Flask** — Web server & routing
- **SQLite** — Persistent link storage

---

*Part of [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol) · Project #18*

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/url-shortener)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t url-shortener .
docker run -p 8000:8000 -e PORT=8000 url-shortener
```
