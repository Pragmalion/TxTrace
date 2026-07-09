from collections import Counter
from pathlib import Path

import networkx as nx
from pyvis.network import Network


def build_graph(address: str, txs: list[dict]) -> nx.Graph:
    G = nx.Graph()
    address = address.lower()
    edge_weights = Counter()

    for tx in txs:
        sender = tx["from"].lower()
        receiver = tx["to"].lower()
        if sender == address:
            edge_weights[(address, receiver)] += tx["value"]
        elif receiver == address:
            edge_weights[(sender, address)] += tx["value"]

    for (a, b), weight in edge_weights.most_common(20):
        G.add_edge(a, b, weight=weight)

    return G


def generate_graph_html(graph: nx.Graph, output_path: str) -> str:
    output_dir = str(Path(output_path).parent)
    net = Network(height="500px", width="100%", directed=False, bgcolor="#0f0f1a", font_color="white")

    sizes = []
    for node in graph.nodes():
        degree = graph.degree(node)
        sizes.append(degree)

    max_size = max(sizes) if sizes else 1

    for node in graph.nodes():
        degree = graph.degree(node)
        is_target = node == list(graph.nodes())[0]
        net.add_node(
            node,
            label=node[:10] + "..." if len(node) > 12 else node,
            title=f"Address: {node}",
            size=15 + (degree / max_size) * 30,
            color="#00d4aa" if node == list(graph.nodes())[0] else "#1a8a7a",
            borderWidth=2 if node == list(graph.nodes())[0] else 1,
        )

    for u, v, data in graph.edges(data=True):
        weight = data.get("weight", 1)
        net.add_edge(u, v, value=weight, title=f"Value: {weight}", color="rgba(0, 212, 170, 0.3)")

    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "stabilization": {"iterations": 100},
        "barnesHut": {"gravitationalConstant": -3000, "springLength": 150}
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 200,
        "zoomView": true
      }
    }
    """)

    net.save_graph(output_path)

    html = Path(output_path).read_text(encoding="utf-8")
    html = html.replace(
        "<body>",
        '<body style="margin:0;background:#0f0f1a">',
    )
    html = html.replace('style="background:#0f0f1a;"', 'style="background:#0f0f1a"')
    Path(output_path).write_text(html, encoding="utf-8")
    return output_path
