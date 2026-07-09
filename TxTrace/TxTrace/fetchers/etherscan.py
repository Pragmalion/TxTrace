import requests
from datetime import datetime

BASE_URL = "https://api.etherscan.io/v2/api"


class EtherscanFetcher:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_transactions(self, address: str, limit: int = 100) -> list[dict]:
        params = {
            "chainid": 1,
            "module": "account",
            "action": "txlist",
            "address": address.lower(),
            "startblock": 0,
            "endblock": 99999999,
            "page": 1,
            "offset": limit,
            "sort": "desc",
            "apikey": self.api_key,
        }
        resp = requests.get(BASE_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") != "1":
            return []
        return [
            {
                "hash": tx["hash"],
                "from": tx["from"],
                "to": tx["to"],
                "value": int(tx["value"]),
                "timestamp": datetime.fromtimestamp(int(tx["timeStamp"])),
                "block": int(tx["blockNumber"]),
            }
            for tx in data["result"]
        ]

    def get_balance(self, address: str) -> int:
        params = {
            "chainid": 1,
            "module": "account",
            "action": "balance",
            "address": address.lower(),
            "tag": "latest",
            "apikey": self.api_key,
        }
        resp = requests.get(BASE_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return int(data.get("result", 0))
