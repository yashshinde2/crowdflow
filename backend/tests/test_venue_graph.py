"""Unit tests for venue graph engine."""

import pytest
from engines.venue.graph import VenueGraph, NodeData, EdgeData


@pytest.fixture
def venue_graph():
    """Create test venue graph."""
    graph = VenueGraph("test-venue")
    
    # Add test nodes
    graph.add_node(NodeData(id="n1", name="Node 1", node_type="gate", capacity=100))
    graph.add_node(NodeData(id="n2", name="Node 2", node_type="junction", capacity=200))
    graph.add_node(NodeData(id="n3", name="Node 3", node_type="zone", capacity=300))
    
    # Add test edges
    graph.add_edge(EdgeData(
        id="e1", source="n1", target="n2",
        length=100.0, width=5.0, capacity=100, base_travel_time=10.0
    ))
    graph.add_edge(EdgeData(
        id="e2", source="n2", target="n3",
        length=150.0, width=6.0, capacity=150, base_travel_time=15.0
    ))
    
    return graph


def test_add_node(venue_graph):
    """Test adding node to graph."""
    assert len(venue_graph.nodes_dict) == 3
    assert "n1" in venue_graph.nodes_dict


def test_add_edge(venue_graph):
    """Test adding edge to graph."""
    assert venue_graph.graph.has_edge("n1", "n2")
    assert venue_graph.graph.has_edge("n2", "n3")


def test_find_path(venue_graph):
    """Test pathfinding."""
    path = venue_graph.find_path("n1", "n3")
    assert path is not None
    assert path[0] == "n1"
    assert path[-1] == "n3"


def test_get_path_distance(venue_graph):
    """Test distance calculation."""
    path = ["n1", "n2", "n3"]
    distance = venue_graph.get_path_distance(path)
    assert distance == 250.0  # 100 + 150


def test_block_edge(venue_graph):
    """Test edge blocking."""
    venue_graph.block_edge("e1")
    assert venue_graph.edges_dict["e1"].blocked is True


def test_graph_statistics(venue_graph):
    """Test graph statistics."""
    stats = venue_graph.get_statistics()
    assert stats["num_nodes"] == 3
    assert stats["num_edges"] == 2
