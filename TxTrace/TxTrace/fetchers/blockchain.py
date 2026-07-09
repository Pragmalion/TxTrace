import requests
from datetime import datetime

BASE_URL = "https://blockstream.info/api"
HEADERS = {"User-Agent": "TxTrace/0.1"}


class BlockchainFetcher:
    def _request(self, path: str, **kwargs):
        return requests.get(f"{BASE_URL}{path}", headers=HEADERS, timeout=30, **kwargs)

    def get_transactions(self, address: str, limit: int = 50) -> list[dict]:
        try:
            resp = self._request(f"/address/{address}/txs")
            resp.raise_for_status()
            raw = resp.json()
        except requests.RequestException:
            return []

        if len(raw) < limit:
            try:
                resp2 = self._request(
                    f"/address/{address}/txs/chain/{raw[-1]['txid']}"
                )
                if resp2.status_code == 200:
                    raw.extend(resp2.json())
            except requests.RequestException:
                pass

        txs = []
        for tx in raw[:limit]:
            value = 0
            addr_lower = address.lower()
            from_addr = "coinbase"

            for vin in tx.get("vin", []):
                prev = vin.get("prevout", {})
                if prev.get("scriptpubkey_address", "").lower() == addr_lower:
                    from_addr = address
                if prev.get("scriptpubkey_address"):
                    from_addr = prev["scriptpubkey_address"]

            for vout in tx.get("vout", []):
                if vout.get("scriptpubkey_address", "").lower() == addr_lower:
                    value += vout["value"]

            if value == 0:
                continue

            ts = datetime.fromtimestamp(
                tx["status"].get("block_time", tx["status"].get("timestamp", 0))
            )

            txs.append(
                {
                    "hash": tx["txid"],
                    "from": from_addr,
                    "to": address,
                    "value": value,
                    "timestamp": ts,
                    "block": tx["status"].get("block_height", 0),
                }
            )
        return txs

    def get_balance(self, address: str) -> int:
        try:
            resp = self._request(f"/address/{address}")
            resp.raise_for_status()
            data = resp.json()
            funded = data["chain_stats"]["funded_txo_sum"]
            spent = data["chain_stats"]["spent_txo_sum"]
            mempool_funded = data["mempool_stats"]["funded_txo_sum"]
            mempool_spent = data["mempool_stats"]["spent_txo_sum"]
            return funded - spent + mempool_funded - mempool_spent
        except (requests.RequestException, KeyError):
            return 0
