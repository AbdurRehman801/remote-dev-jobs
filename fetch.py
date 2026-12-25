"""Fetch remote developer jobs from the Remote OK API and save a clean JSON feed."""
import json, urllib.request, datetime, pathlib

TAGS = ["react", "javascript", "frontend", "typescript", "dev", "engineer", "web-dev"]
KEYS = ["developer","engineer","frontend","front-end","react","javascript","typescript","full stack","full-stack","web dev","software","ui "]
OUT = pathlib.Path(__file__).parent / "data" / "jobs.json"

def fetch(tag):
    req = urllib.request.Request(f"https://remoteok.com/api?tags={tag}",
                                 headers={"User-Agent": "remote-dev-jobs (github.com/AbdurRehman801)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))

def main():
    jobs = {}
    for tag in TAGS:
        try:
            for item in fetch(tag):
                if not isinstance(item, dict) or "id" not in item or "position" not in item:
                    continue
                if not any(k in item.get("position","").lower() for k in KEYS):
                    continue
                jobs[item["id"]] = {
                    "id": item["id"],
                    "title": item.get("position", "").strip(),
                    "company": item.get("company", "").strip(),
                    "logo": item.get("company_logo") or "",
                    "tags": [t for t in item.get("tags", [])][:8],
                    "location": item.get("location") or "Worldwide",
                    "salary_min": item.get("salary_min") or 0,
                    "salary_max": item.get("salary_max") or 0,
                    "date": item.get("date", "")[:10],
                    "url": item.get("url") or f"https://remoteok.com/remote-jobs/{item['id']}",
                }
        except Exception as e:
            print(f"tag {tag} failed: {e}")
    data = sorted(jobs.values(), key=lambda j: j["date"], reverse=True)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                               "count": len(data), "jobs": data}, indent=1))
    print(f"saved {len(data)} jobs")

if __name__ == "__main__":
    main()
