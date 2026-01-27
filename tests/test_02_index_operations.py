"""
Test index operations: create, delete, mappings, settings.
"""
import pytest


class TestIndexCreation:
    """Test creating and deleting indexes."""

    def test_create_index(self, client, test_index):
        """Should create an index."""
        client.indices.create(index=test_index)
        assert client.indices.exists(index=test_index)

    def test_delete_index(self, client):
        """Should delete an index."""
        index_name = "delete-me"
        client.indices.create(index=index_name)
        assert client.indices.exists(index=index_name)
        
        client.indices.delete(index=index_name)
        assert not client.indices.exists(index=index_name)

    def test_create_index_with_settings(self, client, test_index):
        """Should create an index with custom settings."""
        client.indices.create(index=test_index, body={
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0
            }
        })
        
        settings = client.indices.get_settings(index=test_index)
        assert settings[test_index]["settings"]["index"]["number_of_shards"] == "1"
        assert settings[test_index]["settings"]["index"]["number_of_replicas"] == "0"


class TestIndexMappings:
    """Test index mapping operations."""

    def test_create_index_with_mapping(self, client, test_index):
        """Should create an index with field mappings."""
        client.indices.create(index=test_index, body={
            "mappings": {
                "properties": {
                    "title": {"type": "text"},
                    "count": {"type": "integer"}
                }
            }
        })
        
        mapping = client.indices.get_mapping(index=test_index)
        properties = mapping[test_index]["mappings"]["properties"]
        
        assert properties["title"]["type"] == "text"
        assert properties["count"]["type"] == "integer"

    def test_add_field_to_mapping(self, client, test_index):
        """Should add a new field to existing mapping."""
        client.indices.create(index=test_index, body={
            "mappings": {
                "properties": {
                    "title": {"type": "text"}
                }
            }
        })
        
        client.indices.put_mapping(index=test_index, body={
            "properties": {
                "description": {"type": "text"}
            }
        })
        
        mapping = client.indices.get_mapping(index=test_index)
        properties = mapping[test_index]["mappings"]["properties"]
        
        assert "title" in properties
        assert "description" in properties

    def test_mapping_with_keyword_field(self, client, test_index):
        """Keyword fields should not be analyzed."""
        client.indices.create(index=test_index, body={
            "mappings": {
                "properties": {
                    "category": {"type": "keyword"}
                }
            }
        })
        
        mapping = client.indices.get_mapping(index=test_index)
        assert mapping[test_index]["mappings"]["properties"]["category"]["type"] == "keyword"

    def test_mapping_with_multiple_types(self, client, test_index):
        """Should support various field types."""
        client.indices.create(index=test_index, body={
            "mappings": {
                "properties": {
                    "name": {"type": "text"},
                    "price": {"type": "float"},
                    "quantity": {"type": "integer"},
                    "available": {"type": "boolean"},
                    "created_at": {"type": "date"},
                    "tags": {"type": "keyword"}
                }
            }
        })
        
        mapping = client.indices.get_mapping(index=test_index)
        props = mapping[test_index]["mappings"]["properties"]
        
        assert props["name"]["type"] == "text"
        assert props["price"]["type"] == "float"
        assert props["quantity"]["type"] == "integer"
        assert props["available"]["type"] == "boolean"
        assert props["created_at"]["type"] == "date"
        assert props["tags"]["type"] == "keyword"
