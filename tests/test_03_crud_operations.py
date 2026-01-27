"""
Test document CRUD operations: insert, read, update, delete.
"""
import pytest


class TestDocumentInsert:
    """Test inserting documents."""

    def test_insert_document(self, client, products_index):
        """Should insert a single document."""
        doc = {"name": "Keyboard", "price": 150, "category": "electronics"}
        
        response = client.index(index=products_index, body=doc, refresh=True)
        
        assert response["result"] == "created"
        assert "_id" in response

    def test_insert_document_with_id(self, client, products_index):
        """Should insert a document with specified ID."""
        doc = {"name": "Mouse", "price": 50, "category": "electronics"}
        
        response = client.index(index=products_index, id="mouse-001", body=doc, refresh=True)
        
        assert response["result"] == "created"
        assert response["_id"] == "mouse-001"

    def test_insert_multiple_documents(self, client, products_index):
        """Should insert multiple documents."""
        docs = [
            {"name": "Monitor", "price": 300, "category": "electronics"},
            {"name": "Desk", "price": 200, "category": "furniture"},
            {"name": "Chair", "price": 150, "category": "furniture"}
        ]
        
        for doc in docs:
            client.index(index=products_index, body=doc, refresh=True)
        
        count = client.count(index=products_index)
        assert count["count"] == 3


class TestDocumentRead:
    """Test reading documents."""

    def test_get_document_by_id(self, client, products_index):
        """Should retrieve a document by ID."""
        doc = {"name": "Laptop", "price": 1000, "category": "electronics"}
        client.index(index=products_index, id="laptop-001", body=doc, refresh=True)
        
        response = client.get(index=products_index, id="laptop-001")
        
        assert response["_source"]["name"] == "Laptop"
        assert response["_source"]["price"] == 1000

    def test_get_nonexistent_document(self, client, products_index):
        """Should raise error for nonexistent document."""
        from opensearchpy import NotFoundError
        
        with pytest.raises(NotFoundError):
            client.get(index=products_index, id="does-not-exist")

    def test_check_document_exists(self, client, products_index):
        """Should check if document exists."""
        doc = {"name": "Tablet", "price": 500, "category": "electronics"}
        client.index(index=products_index, id="tablet-001", body=doc, refresh=True)
        
        assert client.exists(index=products_index, id="tablet-001")
        assert not client.exists(index=products_index, id="nonexistent")


class TestDocumentUpdate:
    """Test updating documents."""

    def test_update_document_field(self, client, products_index):
        """Should update a single field."""
        doc = {"name": "Headphones", "price": 100, "category": "electronics"}
        client.index(index=products_index, id="headphones-001", body=doc, refresh=True)
        
        client.update(index=products_index, id="headphones-001", body={
            "doc": {"price": 80}
        }, refresh=True)
        
        updated = client.get(index=products_index, id="headphones-001")
        assert updated["_source"]["price"] == 80
        assert updated["_source"]["name"] == "Headphones"

    def test_update_multiple_fields(self, client, products_index):
        """Should update multiple fields."""
        doc = {"name": "Speaker", "price": 200, "category": "electronics", "in_stock": True}
        client.index(index=products_index, id="speaker-001", body=doc, refresh=True)
        
        client.update(index=products_index, id="speaker-001", body={
            "doc": {"price": 180, "in_stock": False}
        }, refresh=True)
        
        updated = client.get(index=products_index, id="speaker-001")
        assert updated["_source"]["price"] == 180
        assert updated["_source"]["in_stock"] == False

    def test_upsert_document(self, client, products_index):
        """Should insert document if it doesn't exist (upsert)."""
        client.update(index=products_index, id="webcam-001", body={
            "doc": {"name": "Webcam", "price": 75},
            "doc_as_upsert": True
        }, refresh=True)
        
        result = client.get(index=products_index, id="webcam-001")
        assert result["_source"]["name"] == "Webcam"


class TestDocumentDelete:
    """Test deleting documents."""

    def test_delete_document(self, client, products_index):
        """Should delete a document by ID."""
        doc = {"name": "Cable", "price": 10, "category": "accessories"}
        client.index(index=products_index, id="cable-001", body=doc, refresh=True)
        
        assert client.exists(index=products_index, id="cable-001")
        
        client.delete(index=products_index, id="cable-001", refresh=True)
        
        assert not client.exists(index=products_index, id="cable-001")

    def test_delete_nonexistent_document(self, client, products_index):
        """Should raise error when deleting nonexistent document."""
        from opensearchpy import NotFoundError
        
        with pytest.raises(NotFoundError):
            client.delete(index=products_index, id="does-not-exist")

    def test_delete_by_query(self, client, products_index):
        """Should delete documents matching a query."""
        docs = [
            {"name": "USB Cable", "price": 10, "category": "accessories"},
            {"name": "HDMI Cable", "price": 15, "category": "accessories"},
            {"name": "Monitor", "price": 300, "category": "electronics"}
        ]
        
        for doc in docs:
            client.index(index=products_index, body=doc, refresh=True)
        
        client.delete_by_query(index=products_index, body={
            "query": {"term": {"category": "accessories"}}
        }, refresh=True)
        
        count = client.count(index=products_index)
        assert count["count"] == 1


class TestBulkOperations:
    """Test bulk insert/update/delete operations."""

    def test_bulk_insert(self, client, products_index):
        """Should insert multiple documents in bulk."""
        actions = [
            {"index": {"_index": products_index, "_id": "bulk-001"}},
            {"name": "Item 1", "price": 10, "category": "misc"},
            {"index": {"_index": products_index, "_id": "bulk-002"}},
            {"name": "Item 2", "price": 20, "category": "misc"},
            {"index": {"_index": products_index, "_id": "bulk-003"}},
            {"name": "Item 3", "price": 30, "category": "misc"}
        ]
        
        response = client.bulk(body=actions, refresh=True)
        
        assert not response["errors"]
        assert client.count(index=products_index)["count"] == 3

    def test_bulk_mixed_operations(self, client, products_index):
        """Should handle mixed bulk operations."""
        # First insert a document
        client.index(index=products_index, id="existing-001", body={
            "name": "Existing", "price": 100, "category": "misc"
        }, refresh=True)
        
        actions = [
            {"index": {"_index": products_index, "_id": "new-001"}},
            {"name": "New Item", "price": 50, "category": "misc"},
            {"update": {"_index": products_index, "_id": "existing-001"}},
            {"doc": {"price": 90}},
            {"delete": {"_index": products_index, "_id": "existing-001"}}
        ]
        
        response = client.bulk(body=actions, refresh=True)
        
        assert not response["errors"]
