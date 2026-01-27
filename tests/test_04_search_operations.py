"""
Test search operations: match, term, bool, fuzzy, range queries.
"""
import pytest


@pytest.fixture
def populated_products(client, products_index):
    """Products index with sample data."""
    products = [
        {"name": "Mechanical Keyboard", "description": "RGB gaming keyboard", "price": 150, "category": "electronics", "in_stock": True},
        {"name": "Wireless Keyboard", "description": "Bluetooth keyboard", "price": 80, "category": "electronics", "in_stock": True},
        {"name": "Keyboard Stand", "description": "Wooden stand for keyboards", "price": 30, "category": "accessories", "in_stock": False},
        {"name": "Gaming Mouse", "description": "High DPI gaming mouse", "price": 60, "category": "electronics", "in_stock": True},
        {"name": "Mouse Pad", "description": "Large gaming mouse pad", "price": 20, "category": "accessories", "in_stock": True},
        {"name": "Monitor 27 inch", "description": "4K display monitor", "price": 400, "category": "electronics", "in_stock": False},
        {"name": "Monitor Arm", "description": "Adjustable monitor arm", "price": 50, "category": "accessories", "in_stock": True}
    ]
    
    for product in products:
        client.index(index=products_index, body=product, refresh=True)
    
    return products_index


class TestMatchQueries:
    """Test full-text match queries."""

    def test_simple_match(self, client, populated_products):
        """Should find documents matching a term."""
        response = client.search(index=populated_products, body={
            "query": {"match": {"name": "keyboard"}}
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 3
        
        names = [hit["_source"]["name"] for hit in hits]
        assert "Mechanical Keyboard" in names
        assert "Wireless Keyboard" in names
        assert "Keyboard Stand" in names

    def test_match_with_operator(self, client, populated_products):
        """Should require all terms with AND operator."""
        response = client.search(index=populated_products, body={
            "query": {
                "match": {
                    "name": {
                        "query": "mechanical keyboard",
                        "operator": "and"
                    }
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 1
        assert hits[0]["_source"]["name"] == "Mechanical Keyboard"

    def test_match_phrase(self, client, populated_products):
        """Should match exact phrase."""
        response = client.search(index=populated_products, body={
            "query": {"match_phrase": {"description": "gaming mouse"}}
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 2


class TestTermQueries:
    """Test exact term queries."""

    def test_term_query_keyword(self, client, populated_products):
        """Should match exact keyword value."""
        response = client.search(index=populated_products, body={
            "query": {"term": {"category": "electronics"}}
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 4
        
        for hit in hits:
            assert hit["_source"]["category"] == "electronics"

    def test_term_query_boolean(self, client, populated_products):
        """Should filter by boolean field."""
        response = client.search(index=populated_products, body={
            "query": {"term": {"in_stock": True}}
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 5
        
        for hit in hits:
            assert hit["_source"]["in_stock"] == True

    def test_terms_query_multiple_values(self, client, populated_products):
        """Should match any of multiple values."""
        response = client.search(index=populated_products, body={
            "query": {"terms": {"category": ["electronics", "accessories"]}}
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 7


class TestBoolQueries:
    """Test boolean compound queries."""

    def test_bool_must(self, client, populated_products):
        """Should require all must clauses."""
        response = client.search(index=populated_products, body={
            "query": {
                "bool": {
                    "must": [
                        {"match": {"name": "keyboard"}},
                        {"term": {"in_stock": True}}
                    ]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 2

    def test_bool_must_not(self, client, populated_products):
        """Should exclude must_not clauses."""
        response = client.search(index=populated_products, body={
            "query": {
                "bool": {
                    "must": [{"term": {"category": "electronics"}}],
                    "must_not": [{"match": {"name": "keyboard"}}]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 2
        
        names = [hit["_source"]["name"] for hit in hits]
        assert "Keyboard" not in " ".join(names)

    def test_bool_should(self, client, populated_products):
        """Should boost documents matching should clauses."""
        response = client.search(index=populated_products, body={
            "query": {
                "bool": {
                    "must": [{"term": {"category": "electronics"}}],
                    "should": [{"match": {"name": "gaming"}}]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 4

    def test_bool_filter(self, client, populated_products):
        """Should filter without affecting score."""
        response = client.search(index=populated_products, body={
            "query": {
                "bool": {
                    "must": [{"match": {"name": "keyboard"}}],
                    "filter": [{"term": {"category": "electronics"}}]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 2


class TestFuzzyQueries:
    """Test fuzzy matching for typo tolerance."""

    def test_fuzzy_match(self, client, populated_products):
        """Should match despite typos."""
        response = client.search(index=populated_products, body={
            "query": {
                "fuzzy": {
                    "name": {
                        "value": "kyboard",
                        "fuzziness": 2
                    }
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) >= 1

    def test_fuzzy_match_auto(self, client, populated_products):
        """Should use automatic fuzziness."""
        response = client.search(index=populated_products, body={
            "query": {
                "fuzzy": {
                    "name": {
                        "value": "moniter",
                        "fuzziness": "AUTO"
                    }
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) >= 1


class TestRangeQueries:
    """Test range queries for numeric/date fields."""

    def test_range_greater_than(self, client, populated_products):
        """Should find documents with price > value."""
        response = client.search(index=populated_products, body={
            "query": {"range": {"price": {"gt": 100}}}
        })
        
        hits = response["hits"]["hits"]
        for hit in hits:
            assert hit["_source"]["price"] > 100

    def test_range_between(self, client, populated_products):
        """Should find documents within price range."""
        response = client.search(index=populated_products, body={
            "query": {"range": {"price": {"gte": 50, "lte": 100}}}
        })
        
        hits = response["hits"]["hits"]
        for hit in hits:
            assert 50 <= hit["_source"]["price"] <= 100


class TestSearchFeatures:
    """Test additional search features."""

    def test_search_with_size(self, client, populated_products):
        """Should limit results with size parameter."""
        response = client.search(index=populated_products, body={
            "query": {"match_all": {}},
            "size": 3
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 3

    def test_search_with_from(self, client, populated_products):
        """Should paginate with from parameter."""
        response = client.search(index=populated_products, body={
            "query": {"match_all": {}},
            "from": 5,
            "size": 10
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) == 2

    def test_search_with_sort(self, client, populated_products):
        """Should sort results."""
        response = client.search(index=populated_products, body={
            "query": {"match_all": {}},
            "sort": [{"price": "asc"}]
        })
        
        hits = response["hits"]["hits"]
        prices = [hit["_source"]["price"] for hit in hits]
        assert prices == sorted(prices)

    def test_search_with_source_filter(self, client, populated_products):
        """Should filter returned fields."""
        response = client.search(index=populated_products, body={
            "query": {"match_all": {}},
            "_source": ["name", "price"]
        })
        
        hits = response["hits"]["hits"]
        for hit in hits:
            assert "name" in hit["_source"]
            assert "price" in hit["_source"]
            assert "description" not in hit["_source"]

    def test_search_with_highlight(self, client, populated_products):
        """Should highlight matching terms."""
        response = client.search(index=populated_products, body={
            "query": {"match": {"name": "keyboard"}},
            "highlight": {
                "fields": {"name": {}}
            }
        })
        
        hits = response["hits"]["hits"]
        for hit in hits:
            assert "highlight" in hit
            assert "<em>" in hit["highlight"]["name"][0]
