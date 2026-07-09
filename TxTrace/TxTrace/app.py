import os
import uuid
from pathlib import Path

from flask import Flask, render_template, request, send_from_directory

from .fetchers.etherscan import EtherscanFetcher
from .fetchers.blockchain import BlockchainFetcher
from .analyzer import Analyzer
from .graph import build_graph, generate_graph_html
from .scam_check import load_scam_db, check_address

app = Flask(__name__)
GRAPH_DIR = Path(app.root_path) / "static" / "graphs"
GRAPH_DIR.mkdir(parents=True, exist_ok=True)


def _is_eth(addr: str) -> bool:
    return addr.startswith("0x") and len(addr) == 42


def _is_btc(addr: str) -> bool:
    return addr.startswith(("1", "3", "bc1"))


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html", result=None)

    addr = request.form.get("address", "").strip()
    limit = int(request.form.get("limit", 50))
    etherscan_key = request.form.get("etherscan_key", os.getenv("ETHERSCAN_KEY", ""))
    no_graph = request.form.get("no_graph") == "on"

    if not addr:
        return render_template("index.html", error="Enter an address")

    if _is_eth(addr):
        if not etherscan_key:
            return render_template("index.html", error="Etherscan API key required for ETH addresses")
        fetcher = EtherscanFetcher(etherscan_key)
    elif _is_btc(addr):
        fetcher = BlockchainFetcher()
    else:
        return render_template("index.html", error="Unrecognized address format")

    try:
        txs = fetcher.get_transactions(addr, limit)
        balance = fetcher.get_balance(addr)
    except Exception as e:
        return render_template("index.html", error=f"API error: {e}")

    analyzer = Analyzer(addr, txs, balance)
    summary = analyzer.summary()

    scam_db = load_scam_db()
    scam_result = check_address(addr, scam_db)
    summary["scam"] = scam_result

    graph_url = None
    if not no_graph and txs:
        G = build_graph(addr, txs)
        filename = f"{uuid.uuid4().hex}.html"
        graph_path = GRAPH_DIR / filename
        generate_graph_html(G, str(graph_path))
        graph_url = f"/static/graphs/{filename}"

    return render_template("index.html", result=summary, graph_url=graph_url)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
