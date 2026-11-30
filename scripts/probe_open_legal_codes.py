"""Discovery only: never imports or certifies legal text."""
import argparse
import datetime
import hashlib
import json
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path

CITIES = ("Copperas Cove", "Gatesville", "Killeen")
BASE = "https://openlegalcodes.org/api/v1/lookup"

def probe(city):
    url = BASE + "?" + urllib.parse.urlencode({"city": city, "state": "TX"})
    record = {"city": city, "state": "TX", "source_url": url,
              "retrieved_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "verification": "unverified"}
    try:
        request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "CharterWatch-discovery/0.1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read(2_000_001)
            record["http_status"] = response.status
            if len(body) > 2_000_000:
                raise ValueError("Response exceeds discovery limit")
            record["sha256"] = hashlib.sha256(body).hexdigest()
            record["response"] = json.loads(body) if body else None
            record["status"] = "pending" if response.status == 202 else "response_requires_review"
    except urllib.error.HTTPError as error:
        record.update(http_status=error.code, status="http_error")
    except (OSError, ValueError) as error:
        record.update(status="probe_failed", error=str(error))
    return record

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    records = [probe(city) for city in CITIES]
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(records, output, indent=2, ensure_ascii=False)
    print("Discovery complete. Responses require manual review; no legal records imported.")

if __name__ == "__main__":
    main()
