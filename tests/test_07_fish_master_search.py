"""
Test fish master ID search functionality with Kuromoji analyzer.
Uses real data from 鮮魚マスタ (Fish Master) spreadsheet.
"""
import pytest


class TestFishProductTokenization:
    """Test Kuromoji tokenization of real fish product names."""

    def test_tuna_karaage_tokenization(self, client):
        """Should tokenize 'まぐろ唐揚げ' into meaningful words, not character chunks."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "まぐろ唐揚げ"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Kuromoji should produce meaningful tokens
        # Not character-based trigrams like: まぐろ / ぐろ唐 / ろ唐揚
        assert len(tokens) <= 3  # Should be 2-3 words, not 4+ trigrams
        assert any("まぐろ" in t or "マグロ" in t for t in tokens)

    def test_sashimi_product_tokenization(self, client):
        """Should tokenize sashimi product names correctly."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "刺身用　アルゼンチン赤えび"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Should identify key terms
        assert len(tokens) < 10  # Not character-by-character
        
    def test_mixed_kanji_hiragana_product(self, client):
        """Should handle products with mixed kanji and hiragana."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "魚屋の海鮮丼（まぐろ入り）"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Should extract meaningful components
        assert len(tokens) >= 2
        assert len(tokens) < 15  # Not character-level

    def test_standard_vs_kuromoji_comparison(self, client):
        """Kuromoji should produce fewer, more meaningful tokens than standard."""
        text = "魚や惣菜　まぐろ唐揚げ"
        
        standard = client.indices.analyze(body={
            "analyzer": "standard",
            "text": text
        })
        
        kuromoji = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": text
        })
        
        # Kuromoji should produce fewer tokens (words vs characters)
        assert len(kuromoji["tokens"]) < len(standard["tokens"])


class TestFishMasterIndex:
    """Test fish master index creation and configuration."""

    @pytest.fixture
    def fish_index(self, client):
        """Create fish master index with Kuromoji analyzer."""
        index_name = "test-fish-master"
        
        if client.indices.exists(index=index_name):
            client.indices.delete(index=index_name)
        
        client.indices.create(index=index_name, body={
            "settings": {
                "analysis": {
                    "analyzer": {
                        "fish_analyzer": {
                            "type": "custom",
                            "tokenizer": "kuromoji_tokenizer",
                            "filter": ["kuromoji_baseform", "lowercase", "ja_stop"]
                        }
                    },
                    "filter": {
                        "ja_stop": {
                            "type": "stop",
                            "stopwords": ["の", "に", "は", "を", "が", "で", "て", "と", "や"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "master_id": {"type": "keyword"},
                    "name": {
                        "type": "text",
                        "analyzer": "fish_analyzer"
                    },
                    "species": {
                        "type": "text",
                        "analyzer": "fish_analyzer",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "category": {"type": "keyword"},
                    "attribute": {"type": "keyword"}
                }
            }
        })
        
        yield index_name
        
        client.indices.delete(index=index_name)

    def test_index_created_with_kuromoji(self, client, fish_index):
        """Fish index should use Kuromoji analyzer."""
        response = client.indices.analyze(index=fish_index, body={
            "analyzer": "fish_analyzer",
            "text": "まぐろ唐揚げ"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        assert len(tokens) >= 1
        assert len(tokens) < 5


class TestFishProductSearch:
    """Test searching fish products with real data from spreadsheet."""

    @pytest.fixture
    def fish_products(self, client):
        """Load real fish product data into test index."""
        index_name = "test-fish-products"
        
        if client.indices.exists(index=index_name):
            client.indices.delete(index=index_name)
        
        client.indices.create(index=index_name, body={
            "settings": {
                "analysis": {
                    "analyzer": {
                        "fish_analyzer": {
                            "type": "custom",
                            "tokenizer": "kuromoji_tokenizer",
                            "filter": ["kuromoji_baseform", "lowercase", "ja_stop"]
                        }
                    },
                    "filter": {
                        "ja_stop": {
                            "type": "stop",
                            "stopwords": ["の", "に", "は", "を", "が", "で", "て", "と", "や"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "master_id": {"type": "keyword"},
                    "name": {
                        "type": "text",
                        "analyzer": "fish_analyzer"
                    },
                    "species": {
                        "type": "text",
                        "analyzer": "fish_analyzer",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "category": {"type": "keyword"}
                }
            }
        })
        
        # Real data from 鮮魚マスタ spreadsheet
        products = [
            # Tuna products (マグロ)
            {"master_id": "3947", "name": "まぐろたたき", "species": "マグロ", "category": "刺身・お造り"},
            {"master_id": "3948", "name": "まぐろ切り落とし", "species": "マグロ", "category": "刺身・お造り"},
            {"master_id": "4205", "name": "まぐろメンチカツ", "species": "マグロ", "category": "店内製造惣菜"},
            {"master_id": "4703", "name": "鉄火丼", "species": "マグロ", "category": "寿司・丼"},
            {"master_id": "4707", "name": "ねぎとろ丼", "species": "マグロ", "category": "寿司・丼"},
            {"master_id": "4934", "name": "魚や惣菜　国産まぐろ唐揚げ", "species": "マグロ", "category": "店内製造惣菜"},
            {"master_id": "4935", "name": "魚や惣菜　まぐろ唐揚げ", "species": "マグロ", "category": "店内製造惣菜"},
            {"master_id": "4959", "name": "マグロの唐揚げ南蛮和え", "species": "マグロ", "category": "店内製造惣菜"},
            
            # Salmon products (サケ/サーモン)
            {"master_id": "4704", "name": "サーモン丼", "species": "サーモン", "category": "寿司・丼"},
            {"master_id": "4914", "name": "魚や惣菜　　さけ唐揚げ", "species": "サケ", "category": "店内製造惣菜"},
            {"master_id": "4504", "name": "天然鮭　塩麹漬け", "species": "サケ", "category": "丸物・切り身"},
            
            # Other karaage products
            {"master_id": "4346", "name": "タコ唐揚げ（さかなまみれ）", "species": "タコ", "category": "店内製造惣菜"},
            {"master_id": "4927", "name": "魚や惣菜　　たこ唐揚げ", "species": "タコ", "category": "店内製造惣菜"},
            {"master_id": "4928", "name": "魚や惣菜　　いか唐揚げ", "species": "イカ", "category": "店内製造惣菜"},
            {"master_id": "4912", "name": "魚や惣菜　　ぶり唐揚げ", "species": "ブリ", "category": "店内製造惣菜"},
            
            # Sashimi products
            {"master_id": "3973", "name": "かつおたたき", "species": "カツオ", "category": "刺身・お造り"},
            {"master_id": "4254", "name": "刺身用　アルゼンチン赤えび", "species": "アカエビ", "category": "刺身・お造り"},
            
            # Other products
            {"master_id": "4203", "name": "あじフライ", "species": "アジ", "category": "店内製造惣菜"},
            {"master_id": "4204", "name": "たこフリッター", "species": "タコ", "category": "店内製造惣菜"},
        ]
        
        for product in products:
            client.index(index=index_name, body=product, refresh=True)
        
        yield index_name
        
        client.indices.delete(index=index_name)

    # === Basic Search Tests ===

    def test_search_tuna_by_hiragana(self, client, fish_products):
        """Search 'まぐろ' should find tuna products."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "まぐろ"}}
        })
        
        hits = response["hits"]["hits"]
        assert response["hits"]["total"]["value"] >= 5
        
        # All results should be tuna-related
        for hit in hits:
            name = hit["_source"]["name"]
            assert "まぐろ" in name.lower() or "マグロ" in name

    def test_search_tuna_by_katakana(self, client, fish_products):
        """Search 'マグロ' should also find tuna products."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "マグロ"}}
        })
        
        # Should find at least マグロの唐揚げ南蛮和え
        assert response["hits"]["total"]["value"] >= 1

    def test_search_karaage_finds_all_types(self, client, fish_products):
        """Search '唐揚げ' should find all karaage products."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "唐揚げ"}}
        })
        
        hits = response["hits"]["hits"]
        # Should find: まぐろ, さけ, たこ, いか, ぶり karaage
        assert response["hits"]["total"]["value"] >= 5
        
        # Verify variety of fish types
        species = set(hit["_source"]["species"] for hit in hits)
        assert len(species) >= 3  # Multiple fish types

    def test_search_tuna_karaage_specific(self, client, fish_products):
        """Search 'まぐろ 唐揚げ' should narrow to tuna karaage only."""
        response = client.search(index=fish_products, body={
            "query": {
                "bool": {
                    "must": [
                        {"match": {"name": "まぐろ"}},
                        {"match": {"name": "唐揚げ"}}
                    ]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        # Should find the 3 tuna karaage products
        assert response["hits"]["total"]["value"] >= 2
        assert response["hits"]["total"]["value"] <= 4
        
        # All should be tuna
        for hit in hits:
            assert hit["_source"]["species"] == "マグロ"

    def test_master_id_returned_correctly(self, client, fish_products):
        """Search should return correct master_id as top result."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "鉄火丼"}}
        })
        
        # 鉄火丼 should be the top-ranked result
        assert response["hits"]["total"]["value"] >= 1
        top_result = response["hits"]["hits"][0]["_source"]
        assert top_result["master_id"] == "4703"
        assert top_result["name"] == "鉄火丼"

    # === Category Filter Tests ===

    def test_filter_by_category_sashimi(self, client, fish_products):
        """Should filter to sashimi category only."""
        response = client.search(index=fish_products, body={
            "query": {
                "bool": {
                    "must": [{"match": {"name": "まぐろ"}}],
                    "filter": [{"term": {"category": "刺身・お造り"}}]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        assert response["hits"]["total"]["value"] >= 2
        
        # All results should be sashimi category
        for hit in hits:
            assert hit["_source"]["category"] == "刺身・お造り"

    def test_filter_by_category_prepared(self, client, fish_products):
        """Should filter to in-store prepared category."""
        response = client.search(index=fish_products, body={
            "query": {
                "bool": {
                    "must": [{"match": {"name": "まぐろ"}}],
                    "filter": [{"term": {"category": "店内製造惣菜"}}]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        
        # All results should be prepared food category
        for hit in hits:
            assert hit["_source"]["category"] == "店内製造惣菜"
        
        # Should find まぐろメンチカツ and まぐろ唐揚げ variants
        assert response["hits"]["total"]["value"] >= 3

    def test_filter_by_category_sushi_don(self, client, fish_products):
        """Should filter to sushi/donburi category."""
        response = client.search(index=fish_products, body={
            "query": {
                "bool": {
                    "filter": [{"term": {"category": "寿司・丼"}}]
                }
            }
        })
        
        hits = response["hits"]["hits"]
        
        for hit in hits:
            assert hit["_source"]["category"] == "寿司・丼"
        
        # Should include 鉄火丼, ねぎとろ丼, サーモン丼
        names = [hit["_source"]["name"] for hit in hits]
        assert any("丼" in name for name in names)

    # === No False Positives Tests ===

    def test_tuna_search_excludes_salmon(self, client, fish_products):
        """Searching 'まぐろ' should NOT return salmon products."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "まぐろ"}}
        })
        
        hits = response["hits"]["hits"]
        
        for hit in hits:
            species = hit["_source"]["species"]
            assert species != "サケ"
            assert species != "サーモン"
            assert "サーモン" not in hit["_source"]["name"]
            assert "鮭" not in hit["_source"]["name"]

    def test_salmon_search_excludes_tuna(self, client, fish_products):
        """Searching 'サーモン' should NOT return tuna products."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "サーモン"}}
        })
        
        hits = response["hits"]["hits"]
        
        for hit in hits:
            species = hit["_source"]["species"]
            assert species != "マグロ"
            assert "まぐろ" not in hit["_source"]["name"].lower()

    def test_tako_search_excludes_ika(self, client, fish_products):
        """Searching 'たこ' should NOT return squid (いか) products."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "たこ"}}
        })
        
        hits = response["hits"]["hits"]
        
        for hit in hits:
            species = hit["_source"]["species"]
            assert species != "イカ"
            name = hit["_source"]["name"]
            assert "いか" not in name.lower()

    # === Species Field Search Tests ===

    def test_search_by_species_field(self, client, fish_products):
        """Should be able to search by species field directly."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"species": "マグロ"}}
        })
        
        hits = response["hits"]["hits"]
        assert response["hits"]["total"]["value"] >= 5
        
        for hit in hits:
            assert hit["_source"]["species"] == "マグロ"

    def test_search_species_keyword_exact(self, client, fish_products):
        """Should filter by exact species using keyword field."""
        response = client.search(index=fish_products, body={
            "query": {
                "term": {"species.keyword": "タコ"}
            }
        })
        
        hits = response["hits"]["hits"]
        assert response["hits"]["total"]["value"] >= 2
        
        for hit in hits:
            assert hit["_source"]["species"] == "タコ"

    # === Practical Workflow Tests ===

    def test_workflow_find_tekka_don(self, client, fish_products):
        """Simulate: Worker made tekka don, needs Master ID."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "鉄火丼"}}
        })
        
        # Tekka don should be top result (other donburi may also match due to 丼 token)
        assert response["hits"]["total"]["value"] >= 1
        result = response["hits"]["hits"][0]["_source"]
        assert result["master_id"] == "4703"
        assert result["name"] == "鉄火丼"

    def test_workflow_find_negitoro_don(self, client, fish_products):
        """Simulate: Worker made negitoro don, needs Master ID."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "ねぎとろ丼"}}
        })
        
        # Negitoro don should be top result
        assert response["hits"]["total"]["value"] >= 1
        result = response["hits"]["hits"][0]["_source"]
        assert result["master_id"] == "4707"
        assert result["name"] == "ねぎとろ丼"

    def test_workflow_find_tuna_karaage_domestic(self, client, fish_products):
        """Simulate: Worker made domestic tuna karaage, needs Master ID."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "国産まぐろ唐揚げ"}}
        })
        
        assert response["hits"]["total"]["value"] >= 1
        result = response["hits"]["hits"][0]["_source"]
        assert result["master_id"] == "4934"

    def test_workflow_partial_search(self, client, fish_products):
        """Workers might type partial product names."""
        response = client.search(index=fish_products, body={
            "query": {"match": {"name": "ねぎとろ"}}
        })
        
        # Should still find ねぎとろ丼
        assert response["hits"]["total"]["value"] >= 1
        names = [hit["_source"]["name"] for hit in response["hits"]["hits"]]
        assert any("ねぎとろ" in name for name in names)

    def test_workflow_multi_match_name_and_species(self, client, fish_products):
        """Search across both name and species fields."""
        response = client.search(index=fish_products, body={
            "query": {
                "multi_match": {
                    "query": "マグロ 刺身",
                    "fields": ["name", "species"]
                }
            }
        })
        
        # Should find tuna sashimi products
        assert response["hits"]["total"]["value"] >= 1


class TestFishSearchRanking:
    """Test that search results are ranked appropriately."""

    @pytest.fixture
    def fish_products_ranking(self, client):
        """Index for testing result ranking."""
        index_name = "test-fish-ranking"
        
        if client.indices.exists(index=index_name):
            client.indices.delete(index=index_name)
        
        client.indices.create(index=index_name, body={
            "settings": {
                "analysis": {
                    "analyzer": {
                        "fish_analyzer": {
                            "type": "custom",
                            "tokenizer": "kuromoji_tokenizer",
                            "filter": ["kuromoji_baseform", "lowercase"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "master_id": {"type": "keyword"},
                    "name": {"type": "text", "analyzer": "fish_analyzer"},
                    "species": {"type": "keyword"},
                    "category": {"type": "keyword"}
                }
            }
        })
        
        products = [
            {"master_id": "4935", "name": "魚や惣菜　まぐろ唐揚げ", "species": "マグロ", "category": "店内製造惣菜"},
            {"master_id": "4934", "name": "魚や惣菜　国産まぐろ唐揚げ", "species": "マグロ", "category": "店内製造惣菜"},
            {"master_id": "4959", "name": "マグロの唐揚げ南蛮和え", "species": "マグロ", "category": "店内製造惣菜"},
            {"master_id": "4710", "name": "魚屋の海鮮丼（まぐろ入り）", "species": "マグロ", "category": "寿司・丼"},
        ]
        
        for product in products:
            client.index(index=index_name, body=product, refresh=True)
        
        yield index_name
        
        client.indices.delete(index=index_name)

    def test_exact_match_ranked_higher(self, client, fish_products_ranking):
        """More exact matches should rank higher."""
        response = client.search(index=fish_products_ranking, body={
            "query": {"match": {"name": "まぐろ唐揚げ"}}
        })
        
        hits = response["hits"]["hits"]
        assert len(hits) >= 2
        
        # The most exact match should be near the top
        top_names = [hit["_source"]["name"] for hit in hits[:2]]
        assert any("まぐろ唐揚げ" in name for name in top_names)
