from collections import Counter
from datetime import datetime


def _fmt_balance(wei: int, decimals: int = 18) -> str:
    if wei == 0:
        return "0"
    whole = wei / 10 ** decimals
    return f"{whole:.6f}".rstrip("0").rstrip(".")


class Analyzer:
    def __init__(self, address: str, txs: list[dict], balance: int):
        self.address = address.lower()
        self.txs = txs
        self.balance = balance

    def summary(self) -> dict:
        result = {
            "address": self.address,
            "balance": self.balance,
            "total_txs": len(self.txs),
        }

        if not self.txs:
            return result

        dates = [tx["timestamp"] for tx in self.txs]
        values = [tx["value"] for tx in self.txs]
        sent = [tx for tx in self.txs if tx["from"].lower() == self.address]
        received = [tx for tx in self.txs if tx["to"].lower() == self.address]

        top_contacts = Counter()
        for tx in self.txs:
            if tx["from"].lower() == self.address:
                top_contacts[tx["to"]] += tx["value"]
            elif tx["to"].lower() == self.address:
                top_contacts[tx["from"]] += tx["value"]

        top = [{"address": addr, "total_value": val} for addr, val in top_contacts.most_common(10) if val > 0]

        is_btc = self.address.startswith(("1", "3", "bc1"))
        decimals = 8 if is_btc else 18
        unit = "BTC" if is_btc else "ETH"

        result.update(
            {
                "total_sent": len(sent),
                "total_received": len(received),
                "total_value_sent": sum(tx["value"] for tx in sent),
                "total_value_received": sum(tx["value"] for tx in received),
                "first_tx": min(dates).isoformat(),
                "last_tx": max(dates).isoformat(),
                "min_value": min(values),
                "max_value": max(values),
                "avg_value": sum(values) // len(values),
                "balance_formatted": f"{_fmt_balance(self.balance, decimals)} {unit}",
                "top_contacts": top,
            }
        )
        return result
