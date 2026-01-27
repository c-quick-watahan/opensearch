"""
Test OpenSearch cluster connection and health.
"""
import pytest


class TestClusterConnection:
    """Verify cluster is running and accessible."""

    def test_cluster_responds(self, client):
        """Cluster should respond to info request."""
        info = client.info()
        assert info is not None
        assert "cluster_name" in info

    def test_cluster_name(self, client):
        """Cluster name should be docker-cluster."""
        info = client.info()
        assert info["cluster_name"] == "docker-cluster"

    def test_cluster_health(self, client):
        """Cluster health should be green or yellow."""
        health = client.cluster.health()
        assert health["status"] in ["green", "yellow"]

    def test_cluster_version(self, client):
        """Cluster should be running OpenSearch."""
        info = client.info()
        assert info["version"]["distribution"] == "opensearch"

    def test_node_count(self, client):
        """Single-node cluster should have one node."""
        health = client.cluster.health()
        assert health["number_of_nodes"] == 1
