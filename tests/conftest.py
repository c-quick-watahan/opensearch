import pytest
from opensearchpy import OpenSearch


@pytest.fixture(scope="session")
def client():
    """OpenSearch client connection."""
    return OpenSearch(
        hosts=[{"host": "localhost", "port": 9200}],
        # http_auth=("admin", "admin"),
        use_ssl=False,
        # verify_certs=False,
        # ssl_show_warn=False
    )


@pytest.fixture
def test_index(client):
    """Create and cleanup a test index."""
    index_name = "test-index"
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)
    
    yield index_name
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)


@pytest.fixture
def products_index(client):
    """Create a products index with mapping."""
    index_name = "test-products"
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)
    
    client.indices.create(index=index_name, body={
        "mappings": {
            "properties": {
                "name": {"type": "text"},
                "description": {"type": "text"},
                "price": {"type": "integer"},
                "category": {"type": "keyword"},
                "in_stock": {"type": "boolean"}
            }
        }
    })
    
    yield index_name
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)


@pytest.fixture
def japanese_index(client):
    """Create an index with Kuromoji analyzer for Japanese text."""
    index_name = "test-japanese"
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)
    
    client.indices.create(index=index_name, body={
        "settings": {
            "analysis": {
                "analyzer": {
                    "japanese_analyzer": {
                        "type": "kuromoji"
                    }
                }
            }
        },
        "mappings": {
            "properties": {
                "title": {
                    "type": "text",
                    "analyzer": "kuromoji"
                },
                "content": {
                    "type": "text",
                    "analyzer": "kuromoji"
                },
                "category": {"type": "keyword"}
            }
        }
    })
    
    yield index_name
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)
