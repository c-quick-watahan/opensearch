"""
Test aggregations and analytics operations.
"""
import pytest


@pytest.fixture
def sales_index(client):
    """Create a sales index with sample data."""
    index_name = "test-sales"
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)
    
    client.indices.create(index=index_name, body={
        "mappings": {
            "properties": {
                "product": {"type": "keyword"},
                "category": {"type": "keyword"},
                "price": {"type": "float"},
                "quantity": {"type": "integer"},
                "date": {"type": "date"}
            }
        }
    })
    
    sales = [
        {"product": "Keyboard", "category": "electronics", "price": 150.0, "quantity": 2, "date": "2024-01-15"},
        {"product": "Mouse", "category": "electronics", "price": 60.0, "quantity": 5, "date": "2024-01-16"},
        {"product": "Monitor", "category": "electronics", "price": 400.0, "quantity": 1, "date": "2024-01-17"},
        {"product": "Desk", "category": "furniture", "price": 200.0, "quantity": 1, "date": "2024-01-18"},
        {"product": "Chair", "category": "furniture", "price": 150.0, "quantity": 3, "date": "2024-01-19"},
        {"product": "Lamp", "category": "furniture", "price": 50.0, "quantity": 4, "date": "2024-01-20"},
        {"product": "Headphones", "category": "electronics", "price": 100.0, "quantity": 2, "date": "2024-01-21"},
        {"product": "Webcam", "category": "electronics", "price": 75.0, "quantity": 3, "date": "2024-01-22"}
    ]
    
    for sale in sales:
        client.index(index=index_name, body=sale, refresh=True)
    
    yield index_name
    
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)


class TestMetricAggregations:
    """Test metric aggregations."""

    def test_avg_aggregation(self, client, sales_index):
        """Should calculate average price."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "avg_price": {"avg": {"field": "price"}}
            }
        })
        
        avg = response["aggregations"]["avg_price"]["value"]
        assert avg > 0

    def test_sum_aggregation(self, client, sales_index):
        """Should calculate total quantity."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "total_quantity": {"sum": {"field": "quantity"}}
            }
        })
        
        total = response["aggregations"]["total_quantity"]["value"]
        assert total == 21

    def test_min_max_aggregation(self, client, sales_index):
        """Should find min and max values."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "min_price": {"min": {"field": "price"}},
                "max_price": {"max": {"field": "price"}}
            }
        })
        
        assert response["aggregations"]["min_price"]["value"] == 50.0
        assert response["aggregations"]["max_price"]["value"] == 400.0

    def test_stats_aggregation(self, client, sales_index):
        """Should return all stats at once."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "price_stats": {"stats": {"field": "price"}}
            }
        })
        
        stats = response["aggregations"]["price_stats"]
        assert "count" in stats
        assert "min" in stats
        assert "max" in stats
        assert "avg" in stats
        assert "sum" in stats

    def test_value_count_aggregation(self, client, sales_index):
        """Should count documents with field."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "product_count": {"value_count": {"field": "product"}}
            }
        })
        
        count = response["aggregations"]["product_count"]["value"]
        assert count == 8


class TestBucketAggregations:
    """Test bucket aggregations."""

    def test_terms_aggregation(self, client, sales_index):
        """Should group by category."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "by_category": {"terms": {"field": "category"}}
            }
        })
        
        buckets = response["aggregations"]["by_category"]["buckets"]
        categories = {bucket["key"]: bucket["doc_count"] for bucket in buckets}
        
        assert categories["electronics"] == 5
        assert categories["furniture"] == 3

    def test_range_aggregation(self, client, sales_index):
        """Should group by price range."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "price_ranges": {
                    "range": {
                        "field": "price",
                        "ranges": [
                            {"to": 100},
                            {"from": 100, "to": 200},
                            {"from": 200}
                        ]
                    }
                }
            }
        })
        
        buckets = response["aggregations"]["price_ranges"]["buckets"]
        assert len(buckets) == 3

    def test_histogram_aggregation(self, client, sales_index):
        """Should create price histogram."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "price_histogram": {
                    "histogram": {
                        "field": "price",
                        "interval": 100
                    }
                }
            }
        })
        
        buckets = response["aggregations"]["price_histogram"]["buckets"]
        assert len(buckets) > 0

    def test_date_histogram_aggregation(self, client, sales_index):
        """Should group by date."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "sales_by_day": {
                    "date_histogram": {
                        "field": "date",
                        "calendar_interval": "day"
                    }
                }
            }
        })
        
        buckets = response["aggregations"]["sales_by_day"]["buckets"]
        assert len(buckets) == 8


class TestNestedAggregations:
    """Test nested aggregations."""

    def test_nested_agg_avg_per_category(self, client, sales_index):
        """Should calculate average price per category."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "by_category": {
                    "terms": {"field": "category"},
                    "aggs": {
                        "avg_price": {"avg": {"field": "price"}}
                    }
                }
            }
        })
        
        buckets = response["aggregations"]["by_category"]["buckets"]
        
        for bucket in buckets:
            assert "avg_price" in bucket
            assert bucket["avg_price"]["value"] > 0

    def test_nested_agg_stats_per_category(self, client, sales_index):
        """Should calculate stats per category."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "by_category": {
                    "terms": {"field": "category"},
                    "aggs": {
                        "price_stats": {"stats": {"field": "price"}},
                        "total_quantity": {"sum": {"field": "quantity"}}
                    }
                }
            }
        })
        
        buckets = response["aggregations"]["by_category"]["buckets"]
        
        for bucket in buckets:
            assert "price_stats" in bucket
            assert "total_quantity" in bucket


class TestFilteredAggregations:
    """Test aggregations with filters."""

    def test_filtered_aggregation(self, client, sales_index):
        """Should aggregate only filtered documents."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "query": {
                "term": {"category": "electronics"}
            },
            "aggs": {
                "avg_price": {"avg": {"field": "price"}}
            }
        })
        
        avg = response["aggregations"]["avg_price"]["value"]
        assert avg > 0

    def test_filter_aggregation(self, client, sales_index):
        """Should use filter within aggregation."""
        response = client.search(index=sales_index, body={
            "size": 0,
            "aggs": {
                "expensive_items": {
                    "filter": {"range": {"price": {"gte": 100}}},
                    "aggs": {
                        "avg_price": {"avg": {"field": "price"}}
                    }
                }
            }
        })
        
        filtered_avg = response["aggregations"]["expensive_items"]["avg_price"]["value"]
        assert filtered_avg >= 100
