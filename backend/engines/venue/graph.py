"""Venue graph engine using NetworkX."""

from typing import Dict, List, Tuple, Optional, Set
import networkx as nx
from dataclasses import dataclass, field

from app.db.models.venue import Venue, VenueNode, VenueEdge


@dataclass
class NodeData:
    """Node properties in venue graph."""
    id: str
    name: str
    node_type: str
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    capacity: int = 0
    area: float = 0.0
    zone_id: Optional[str] = None
    active: bool = True


@dataclass
class EdgeData:
    """Edge properties in venue graph."""
    id: str
    source: str
    target: str
    length: float
    width: float
    capacity: int
    base_travel_time: float
    active: bool = True
    blocked: bool = False


class VenueGraph:
    """Represents venue as a directed graph."""

    def __init__(self, venue_id: str):
        """Initialize venue graph."""
        self.venue_id = venue_id
        self.graph: nx.DiGraph = nx.DiGraph()
        self.nodes_dict: Dict[str, NodeData] = {}
        self.edges_dict: Dict[str, EdgeData] = {}

    def add_node(self, node_data: NodeData) -> None:
        """Add node to graph."""
        self.nodes_dict[node_data.id] = node_data
        self.graph.add_node(
            node_data.id,
            name=node_data.name,
            node_type=node_data.node_type,
            x=node_data.x,
            y=node_data.y,
            z=node_data.z,
            capacity=node_data.capacity,
            area=node_data.area,
            zone_id=node_data.zone_id,
            active=node_data.active,
        )

    def add_edge(self, edge_data: EdgeData) -> None:
        """Add edge to graph with weight for pathfinding."""
        self.edges_dict[edge_data.id] = edge_data
        
        # Weight is travel time (seconds)
        weight = edge_data.base_travel_time
        
        self.graph.add_edge(
            edge_data.source,
            edge_data.target,
            id=edge_data.id,
            length=edge_data.length,
            width=edge_data.width,
            capacity=edge_data.capacity,
            base_travel_time=edge_data.base_travel_time,
            weight=weight,
            active=edge_data.active,
            blocked=edge_data.blocked,
        )

    def block_edge(self, edge_id: str) -> None:
        """Block an edge (e.g., emergency closure)."""
        if edge_id in self.edges_dict:
            self.edges_dict[edge_id].blocked = True
            # Find edge in graph and update
            for source, target, key, data in self.graph.edges(keys=True, data=True):
                if data.get("id") == edge_id:
                    self.graph[source][target][key]["blocked"] = True

    def unblock_edge(self, edge_id: str) -> None:
        """Unblock an edge."""
        if edge_id in self.edges_dict:
            self.edges_dict[edge_id].blocked = False
            for source, target, key, data in self.graph.edges(keys=True, data=True):
                if data.get("id") == edge_id:
                    self.graph[source][target][key]["blocked"] = False

    def get_neighbors(self, node_id: str) -> List[str]:
        """Get list of neighboring node IDs."""
        if node_id not in self.graph:
            return []
        return list(self.graph.successors(node_id))

    def get_node(self, node_id: str) -> Optional[NodeData]:
        """Get node data."""
        return self.nodes_dict.get(node_id)

    def get_edge(self, source: str, target: str) -> Optional[EdgeData]:
        """Get edge data between two nodes."""
        if self.graph.has_edge(source, target):
            edge_data = self.graph[source][target]
            edge_id = edge_data.get("id")
            return self.edges_dict.get(edge_id)
        return None

    def get_edge_by_id(self, edge_id: str) -> Optional[EdgeData]:
        """Get edge by ID."""
        return self.edges_dict.get(edge_id)

    def get_active_edges_from(self, node_id: str) -> List[Tuple[str, str]]:
        """Get active (non-blocked) outgoing edges from node."""
        active_edges = []
        if node_id in self.graph:
            for target in self.graph.successors(node_id):
                edge_data = self.graph[node_id][target]
                if edge_data.get("active") and not edge_data.get("blocked"):
                    active_edges.append((node_id, target))
        return active_edges

    def find_path(
        self,
        source: str,
        target: str,
        exclude_blocked: bool = True,
    ) -> Optional[List[str]]:
        """Find shortest path using Dijkstra algorithm."""
        try:
            if exclude_blocked:
                # Create subgraph excluding blocked edges
                active_edges = [
                    (u, v) for u, v, data in self.graph.edges(data=True)
                    if data.get("active") and not data.get("blocked")
                ]
                if not active_edges:
                    return None
                subgraph = self.graph.edge_subgraph(active_edges)
                if source not in subgraph or target not in subgraph:
                    return None
                path = nx.shortest_path(subgraph, source, target, weight="weight")
            else:
                if source not in self.graph or target not in self.graph:
                    return None
                path = nx.shortest_path(self.graph, source, target, weight="weight")
            return path
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def find_ksp(
        self,
        source: str,
        target: str,
        k: int = 3,
        exclude_blocked: bool = True,
    ) -> List[List[str]]:
        """Find k shortest paths."""
        try:
            if exclude_blocked:
                active_edges = [
                    (u, v) for u, v, data in self.graph.edges(data=True)
                    if data.get("active") and not data.get("blocked")
                ]
                if not active_edges:
                    return []
                subgraph = self.graph.edge_subgraph(active_edges)
                if source not in subgraph or target not in subgraph:
                    return []
                paths = list(nx.shortest_simple_paths(subgraph, source, target, weight="weight", k=k))
            else:
                if source not in self.graph or target not in self.graph:
                    return []
                paths = list(nx.shortest_simple_paths(self.graph, source, target, weight="weight", k=k))
            return paths
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []

    def get_path_distance(self, path: List[str]) -> float:
        """Calculate total distance (meters) of a path."""
        total = 0.0
        for i in range(len(path) - 1):
            edge_data = self.get_edge(path[i], path[i + 1])
            if edge_data:
                total += edge_data.length
        return total

    def get_path_travel_time(self, path: List[str]) -> float:
        """Calculate total travel time (seconds) of a path."""
        total = 0.0
        for i in range(len(path) - 1):
            edge_data = self.get_edge(path[i], path[i + 1])
            if edge_data:
                total += edge_data.base_travel_time
        return total

    def get_nodes_by_type(self, node_type: str) -> List[NodeData]:
        """Get all nodes of a specific type."""
        return [
            node for node in self.nodes_dict.values()
            if node.node_type == node_type
        ]

    def get_gates(self) -> List[NodeData]:
        """Get all gate nodes."""
        return self.get_nodes_by_type("gate")

    def get_exits(self) -> List[NodeData]:
        """Get all exit nodes (including emergency)."""
        exits = []
        for node in self.nodes_dict.values():
            if node.node_type in ("exit", "emergency_exit"):
                exits.append(node)
        return exits

    def is_connected(self, source: str, target: str) -> bool:
        """Check if there's a path between nodes."""
        try:
            # Create subgraph of active edges only
            active_edges = [
                (u, v) for u, v, data in self.graph.edges(data=True)
                if data.get("active") and not data.get("blocked")
            ]
            if not active_edges:
                return False
            subgraph = self.graph.edge_subgraph(active_edges)
            return nx.has_path(subgraph, source, target)
        except (nx.NetworkXError, nx.NodeNotFound):
            return False

    def get_statistics(self) -> Dict:
        """Get graph statistics."""
        return {
            "num_nodes": self.graph.number_of_nodes(),
            "num_edges": self.graph.number_of_edges(),
            "is_connected": nx.is_strongly_connected(self.graph),
            "average_degree": sum(dict(self.graph.degree()).values()) / max(self.graph.number_of_nodes(), 1),
        }
