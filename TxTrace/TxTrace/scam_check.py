import json
from pathlib import Path
import requests

KNOWN_SCAM_API = "https://api.cryptoscamdb.org/v1/addresses"


def load_scam_db(path: str | None = None) -> set[str]:
    if path is None:
        path = Path(__file__).parent.parent / "data" / "known_scam.json"
    else:
        path = Path(path)

    addresses = set()

    if path.exists():
        with open(path) as f:
            addresses.update(addr.lower() for addr in json.load(f))

    try:
        resp = requests.get(KNOWN_SCAM_API, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            for entry in data.get("data", []):
                if "address" in entry:
                    addresses.add(entry["address"].lower())
                if "coinAddress" in entry:
                    addresses.add(entry["coinAddress"].lower())
    except requests.RequestException:
        pass

    return addresses


def check_address(address: str, scam_db: set[str]) -> dict:
    address = address.lower()
    if address in scam_db:
        return {"flagged": True, "source": "known scam / phishing database"}
    return {"flagged": False, "source": None}
