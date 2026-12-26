"""Fetch remote developer jobs from the Remote OK API and save a clean JSON feed."""
import json, urllib.request, datetime, pathlib

TAGS = ["react", "javascript", "frontend", "typescript", "dev", "engineer", "web-dev", "wordpress"]
KEYS = ["developer","engineer","frontend","front-end","react","javascript","typescript","full stack","full-stack","web dev","software","ui ","wordpress","junior","intern"]
OUT = pathlib.Path(__file__).parent / "data" / "jobs.json"
KEEP = ["react","next.js","nextjs","javascript","typescript","frontend","front-end","wordpress","php","junior","internship","intern","senior","full stack","node","vue","angular","html","css","tailwind","shopify"]
def clean_tags(tags):
    tags=[str(x).lower() for x in tags]
    return sorted(tags, key=lambda x: KEEP.index(x) if x in KEEP else 99)[:8]

def fetch(tag):
    req = urllib.request.Request(f"https://remoteok.com/api?tags={tag}",
                                 headers={"User-Agent": "remote-dev-jobs (github.com/AbdurRehman801)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))

def fetch_arbeitnow(jobs):
    """Second source: Arbeitnow job board API (free, no key). Remote dev roles only."""
    try:
        req = urllib.request.Request("https://www.arbeitnow.com/api/job-board-api",
                                     headers={"User-Agent": "remote-dev-jobs (github.com/AbdurRehman801)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode("utf-8", "ignore")).get("data", [])
        added = 0
        for item in data:
            title = (item.get("title") or "").strip()
            if not item.get("remote") or not any(k in title.lower() for k in KEYS):
                continue
            jid = "arb-" + item.get("slug", title)
            if jid in jobs:
                continue
            ts = item.get("created_at") or 0
            date = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d") if ts else ""
            jobs[jid] = {
                "id": jid, "title": title,
                "company": (item.get("company_name") or "").strip(),
                "logo": "", "tags": clean_tags(item.get("tags", [])),
                "location": item.get("location") or "Remote",
                "salary_min": 0, "salary_max": 0, "date": date,
                "url": item.get("url") or "https://www.arbeitnow.com",
            }
            added += 1
        print(f"arbeitnow added {added}")
    except Exception as e:
        print(f"arbeitnow failed: {e}")

def fetch_remotive(jobs):
    """Third source: Remotive API (free, no key). Software-dev category."""
    try:
        req = urllib.request.Request("https://remotive.com/api/remote-jobs?category=software-dev&limit=100",
                                     headers={"User-Agent": "remote-dev-jobs (github.com/AbdurRehman801)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode("utf-8", "ignore")).get("jobs", [])
        added = 0
        for item in data:
            title = (item.get("title") or "").strip()
            if not any(k in title.lower() for k in KEYS):
                continue
            jid = "rem-" + str(item.get("id", title))
            if jid in jobs:
                continue
            jobs[jid] = {
                "id": jid, "title": title,
                "company": (item.get("company_name") or "").strip(),
                "logo": item.get("company_logo") or "",
                "tags": clean_tags(item.get("tags", [])),
                "location": item.get("candidate_required_location") or "Worldwide",
                "salary_min": 0, "salary_max": 0,
                "date": (item.get("publication_date") or "")[:10],
                "url": item.get("url") or "https://remotive.com",
            }
            added += 1
        print(f"remotive added {added}")
    except Exception as e:
        print(f"remotive failed: {e}")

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
                    "tags": clean_tags(item.get("tags", [])),
                    "location": item.get("location") or "Worldwide",
                    "salary_min": item.get("salary_min") or 0,
                    "salary_max": item.get("salary_max") or 0,
                    "date": item.get("date", "")[:10],
                    "url": item.get("url") or f"https://remoteok.com/remote-jobs/{item['id']}",
                }
        except Exception as e:
            print(f"tag {tag} failed: {e}")
    fetch_arbeitnow(jobs)
    fetch_remotive(jobs)
    data = sorted(jobs.values(), key=lambda j: j["date"], reverse=True)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                               "count": len(data), "jobs": data}, indent=1))
    print(f"saved {len(data)} jobs")

if __name__ == "__main__":
    main()
