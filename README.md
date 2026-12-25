# Remote Dev Jobs — Live Dashboard

A premium, auto-updating dashboard of remote developer jobs for React, Next.js,
JavaScript and frontend developers.

**Live site:** https://abdurrehman801.github.io/remote-dev-jobs/

## How it works

- `fetch.py` pulls developer roles from the [Remote OK](https://remoteok.com) API,
  filters them to engineering titles and saves a clean feed to `data/jobs.json`.
- GitHub Actions runs the fetch **every day at 06:00 UTC** and commits the refreshed feed.
- `index.html` is a dependency-free dashboard with search, skill filters,
  salary sorting and live stats — hosted free on GitHub Pages.

## Run locally

```bash
python3 fetch.py
python3 -m http.server
```

Then open http://localhost:8000

## Tech

Python · JavaScript · HTML/CSS · GitHub Actions · GitHub Pages

Built by [Yasir Abdul Rehman](https://yasir-abdul-rehman-portfolio.vercel.app/) — React & Next.js developer, Karachi, Pakistan.
Job data source: [Remote OK](https://remoteok.com).
