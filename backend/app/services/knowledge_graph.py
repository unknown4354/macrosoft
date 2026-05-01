import networkx as nx
import re
import json


class KnowledgeGraph:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self.graph = nx.DiGraph()

    def extract_entities(self, text: str) -> list[dict]:
        entities = []
        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            words = sentence.split()
            i = 0
            while i < len(words):
                if words[i][0:1].isupper() and not (i == 0 and len(words[i]) < 3):
                    entity_parts = [words[i]]
                    j = i + 1
                    while j < len(words) and words[j][0:1].isupper():
                        entity_parts.append(words[j])
                        j += 1
                    entity_name = " ".join(entity_parts)
                    entity_name = re.sub(r'[^\w\s-]', '', entity_name).strip()
                    if len(entity_name) > 1:
                        entities.append({"name": entity_name, "type": "concept"})
                    i = j
                else:
                    i += 1
        seen = set()
        unique = []
        for e in entities:
            if e["name"].lower() not in seen:
                seen.add(e["name"].lower())
                unique.append(e)
        return unique

    def add_document(self, doc_id: str, text: str, modality: str, metadata: dict = None):
        doc_node = f"doc_{doc_id}"
        self.graph.add_node(doc_node, type="document", modality=modality, label=doc_id[:8])

        entities = self.extract_entities(text)
        for entity in entities[:20]:
            entity_node = f"entity_{entity['name'].lower().replace(' ', '_')}"
            self.graph.add_node(entity_node, type="entity", label=entity["name"], entity_type=entity["type"])
            self.graph.add_edge(doc_node, entity_node, relation="mentions")

        if metadata:
            for key, value in metadata.items():
                if isinstance(value, str) and len(value) < 50:
                    meta_node = f"meta_{key}_{value.lower().replace(' ', '_')}"
                    self.graph.add_node(meta_node, type="metadata", label=f"{key}: {value}")
                    self.graph.add_edge(doc_node, meta_node, relation="has_metadata")

    def find_related(self, query: str, max_depth: int = 2) -> list[dict]:
        entities = self.extract_entities(query)
        related = []
        for entity in entities:
            entity_node = f"entity_{entity['name'].lower().replace(' ', '_')}"
            if entity_node in self.graph:
                neighbors = nx.single_source_shortest_path_length(self.graph, entity_node, cutoff=max_depth)
                for node, depth in neighbors.items():
                    node_data = self.graph.nodes[node]
                    if node_data.get("type") == "document":
                        related.append({
                            "doc_id": node_data.get("label", node),
                            "relation": f"via {entity['name']}",
                            "depth": depth,
                        })
        return related

    def get_subgraph(self, center_node: str = None, max_nodes: int = 50) -> dict:
        if self.graph.number_of_nodes() == 0:
            return {"nodes": [], "edges": [], "stats": self.get_stats()}

        if center_node and center_node in self.graph:
            neighbors = set()
            for node in nx.single_source_shortest_path_length(self.graph, center_node, cutoff=2):
                neighbors.add(node)
                if len(neighbors) >= max_nodes:
                    break
            subgraph = self.graph.subgraph(neighbors)
        else:
            nodes = list(self.graph.nodes())[:max_nodes]
            subgraph = self.graph.subgraph(nodes)

        nodes = []
        for node, data in subgraph.nodes(data=True):
            nodes.append({
                "id": node,
                "label": data.get("label", node),
                "type": data.get("type", "unknown"),
                "modality": data.get("modality", ""),
            })

        edges = []
        for u, v, data in subgraph.edges(data=True):
            edges.append({
                "source": u,
                "target": v,
                "relation": data.get("relation", "related"),
            })

        return {"nodes": nodes, "edges": edges, "stats": self.get_stats()}

    def get_stats(self) -> dict:
        node_types = {}
        for _, data in self.graph.nodes(data=True):
            t = data.get("type", "unknown")
            node_types[t] = node_types.get(t, 0) + 1
        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "node_types": node_types,
        }
