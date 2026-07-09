import argparse
import sys
import os
from pathlib import Path

from .fetchers.etherscan import EtherscanFetcher
from .fetchers.blockchain import BlockchainFetcher
from .analyzer import Analyzer
from .graph import build_graph, generate_graph_html
from .scam_check import load_scam_db, check_address
from .reporter import save_json_report, save_html_report


def is_eth_address(addr: str) -> bool:
    return addr.startswith("0x") and len(addr) == 42


def is_btc_address(addr: str) -> bool:
    return addr.startswith(("1", "3", "bc1"))


def main():
    parser = argparse.ArgumentParser(
        description="TxTrace — crypto address transaction investigator"
    )
    parser.add_argument("address", help="ETH (0x...) or BTC address")
    parser.add_argument(
        "--etherscan-key",
        default=os.getenv("ETHERSCAN_KEY", ""),
        help="Etherscan API key (or set ETHERSCAN_KEY env var)",
    )
    parser.add_argument(
        "--limit", type=int, default=50, help="Number of transactions to fetch"
    )
    parser.add_argument(
        "--scam-db", help="Path to scam addresses JSON file"
    )
    parser.add_argument(
        "--output", "-o", default=".", help="Output directory for reports"
    )
    parser.add_argument(
        "--no-graph", action="store_true", help="Skip graph generation"
    )

    args = parser.parse_args()
    addr = args.address.strip()
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    if is_eth_address(addr):
        if not args.etherscan_key:
            print("Error: Etherscan API key required for ETH addresses")
            print("Set via --etherscan-key or ETHERSCAN_KEY env var")
            sys.exit(1)
        print(f"[+] Fetching ETH transactions for {addr} ...")
        fetcher = EtherscanFetcher(args.etherscan_key)
    elif is_btc_address(addr):
        print(f"[+] Fetching BTC transactions for {addr} ...")
        fetcher = BlockchainFetcher()
    else:
        print(f"Error: Unknown address format: {addr}")
        sys.exit(1)

    txs = fetcher.get_transactions(addr, args.limit)
    balance = fetcher.get_balance(addr)
    print(f"    Balance: {balance}")
    print(f"    Transactions: {len(txs)}")
    if not txs:
        print("    ⚠ No transactions fetched. API may be unavailable or rate-limited.")

    print("[+] Analyzing ...")
    analyzer = Analyzer(addr, txs, balance)
    summary = analyzer.summary()

    print("[+] Checking scam databases ...")
    scam_db = load_scam_db(args.scam_db)
    scam_result = check_address(addr, scam_db)
    summary["scam"] = scam_result
    if scam_result["flagged"]:
        print("    ⚠ ADDRESS FLAGGED IN SCAM DATABASE")

    graph_path = None
    if not args.no_graph and txs:
        print("[+] Building interactive transaction graph ...")
        G = build_graph(addr, txs)
        graph_path = generate_graph_html(G, str(output_dir / "graph.html"))

    print("[+] Generating reports ...")
    json_path = save_json_report(summary, str(output_dir))
    html_path = save_html_report(summary, graph_path, str(output_dir))
    print(f"\n[+] Done! Reports saved:")
    print(f"    JSON: {json_path}")
    print(f"    HTML: {html_path}")
