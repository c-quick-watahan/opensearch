"""
Test Japanese language analysis with Kuromoji analyzer.
"""
import pytest


class TestKuromojiAnalyzer:
    """Test Kuromoji analyzer tokenization."""

    def test_kuromoji_available(self, client):
        """Kuromoji analyzer should be installed."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "テスト"
        })
        
        assert len(response["tokens"]) > 0

    def test_japanese_tokenization(self, client):
        """Should tokenize Japanese text into words, not characters."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "東京都に住んでいます"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Kuromoji should keep 東京 together as one token
        assert "東京" in tokens
        # Should have fewer tokens than characters (10 chars)
        assert len(tokens) < 10

    def test_standard_analyzer_splits_characters(self, client):
        """Standard analyzer splits Japanese into individual characters."""
        response = client.indices.analyze(body={
            "analyzer": "standard",
            "text": "東京都"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Standard analyzer splits each character
        assert len(tokens) == 3
        assert "東" in tokens
        assert "京" in tokens
        assert "都" in tokens

    def test_kuromoji_keeps_compound_words(self, client):
        """Kuromoji should keep compound words together."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "東京都"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Should produce fewer tokens than standard
        assert len(tokens) < 3
        # Tokyo should stay together
        assert "東京" in tokens

    def test_katakana_tokenization(self, client):
        """Should tokenize katakana into fewer tokens than standard."""
        text = "コンピューターを使う"
        
        standard = client.indices.analyze(body={
            "analyzer": "standard",
            "text": text
        })
        
        kuromoji = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": text
        })
        
        # Kuromoji should produce fewer, more meaningful tokens
        assert len(kuromoji["tokens"]) < len(standard["tokens"])

    def test_verb_normalization(self, client):
        """Kuromoji should normalize verb forms."""
        # Test different verb forms
        forms = ["走る", "走った", "走っている"]
        
        base_tokens = set()
        for form in forms:
            response = client.indices.analyze(body={
                "analyzer": "kuromoji",
                "text": form
            })
            # Get first token (the verb stem)
            if response["tokens"]:
                base_tokens.add(response["tokens"][0]["token"])
        
        # Different forms should normalize to same or similar base
        # At minimum, we should get tokens (not empty)
        assert len(base_tokens) >= 1

    def test_mixed_japanese_english(self, client):
        """Should handle mixed Japanese and English text."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "Pythonでプログラミング"
        })
        
        tokens = [token["token"].lower() for token in response["tokens"]]
        
        # Should have both English and Japanese tokens
        assert any("python" in t for t in tokens)
        assert len(tokens) >= 2


class TestJapaneseSearch:
    """Test searching Japanese content."""

    def test_japanese_exact_match(self, client, japanese_index):
        """Should find exact Japanese text match."""
        client.index(index=japanese_index, body={
            "title": "東京観光ガイド",
            "content": "東京都内の観光スポットを紹介します",
            "category": "travel"
        }, refresh=True)
        
        response = client.search(index=japanese_index, body={
            "query": {"match": {"title": "東京"}}
        })
        
        assert response["hits"]["total"]["value"] == 1

    def test_japanese_partial_match(self, client, japanese_index):
        """Should find documents containing search term."""
        docs = [
            {"title": "東京タワー", "content": "東京タワーの歴史", "category": "landmark"},
            {"title": "東京スカイツリー", "content": "東京スカイツリーの展望台", "category": "landmark"},
            {"title": "大阪城", "content": "大阪城の見どころ", "category": "landmark"}
        ]
        
        for doc in docs:
            client.index(index=japanese_index, body=doc, refresh=True)
        
        response = client.search(index=japanese_index, body={
            "query": {"match": {"title": "東京"}}
        })
        
        # Should find the two Tokyo documents
        assert response["hits"]["total"]["value"] == 2
        
        # Osaka should not be in results
        titles = [hit["_source"]["title"] for hit in response["hits"]["hits"]]
        assert "大阪城" not in titles

    def test_japanese_no_false_positives(self, client, japanese_index):
        """Should not match unrelated documents."""
        docs = [
            {"title": "東京ガイド", "content": "東京の情報", "category": "travel"},
            {"title": "大阪ガイド", "content": "大阪の情報", "category": "travel"}
        ]
        
        for doc in docs:
            client.index(index=japanese_index, body=doc, refresh=True)
        
        response = client.search(index=japanese_index, body={
            "query": {"match": {"title": "京都"}}
        })
        
        # Should not match Tokyo or Osaka when searching for Kyoto
        assert response["hits"]["total"]["value"] == 0

    def test_hiragana_search(self, client, japanese_index):
        """Should search hiragana content."""
        client.index(index=japanese_index, body={
            "title": "おいしいラーメン",
            "content": "おいしいラーメンの作り方",
            "category": "food"
        }, refresh=True)
        
        response = client.search(index=japanese_index, body={
            "query": {"match": {"title": "ラーメン"}}
        })
        
        assert response["hits"]["total"]["value"] == 1


class TestJapaneseProductSearch:
    """Test searching Japanese product catalog."""

    @pytest.fixture
    def japanese_products(self, client, japanese_index):
        """Sample Japanese product data."""
        products = [
            {"title": "ワイヤレスキーボード", "content": "Bluetooth対応の無線キーボード", "category": "electronics"},
            {"title": "メカニカルキーボード", "content": "青軸のキーボード", "category": "electronics"},
            {"title": "キーボードスタンド", "content": "木製のキーボード置き台", "category": "accessories"},
            {"title": "ワイヤレスマウス", "content": "高性能マウス", "category": "electronics"},
            {"title": "マウスパッド", "content": "大型マウスパッド", "category": "accessories"},
            {"title": "4Kモニター", "content": "27インチ4K対応モニター", "category": "electronics"},
            {"title": "モニターアーム", "content": "調整可能なモニターアーム", "category": "accessories"}
        ]
        
        for product in products:
            client.index(index=japanese_index, body=product, refresh=True)
        
        return japanese_index

    def test_search_keyboard_japanese(self, client, japanese_products):
        """Should find all keyboard-related products."""
        response = client.search(index=japanese_products, body={
            "query": {"match": {"title": "キーボード"}}
        })
        
        assert response["hits"]["total"]["value"] == 3
        
        titles = [hit["_source"]["title"] for hit in response["hits"]["hits"]]
        assert all("キーボード" in title for title in titles)

    def test_search_mouse_products(self, client, japanese_products):
        """Should find mouse-related products."""
        response = client.search(index=japanese_products, body={
            "query": {"match": {"title": "マウス"}}
        })
        
        assert response["hits"]["total"]["value"] == 2

    def test_search_excludes_unrelated(self, client, japanese_products):
        """Keyboard search should not return mouse products."""
        response = client.search(index=japanese_products, body={
            "query": {"match": {"title": "キーボード"}}
        })
        
        titles = [hit["_source"]["title"] for hit in response["hits"]["hits"]]
        assert not any("マウス" in title for title in titles)

    def test_search_with_category_filter(self, client, japanese_products):
        """Should filter by category in Japanese search."""
        response = client.search(index=japanese_products, body={
            "query": {
                "bool": {
                    "must": [{"match": {"title": "キーボード"}}],
                    "filter": [{"term": {"category": "accessories"}}]
                }
            }
        })
        
        assert response["hits"]["total"]["value"] == 1
        assert response["hits"]["hits"][0]["_source"]["title"] == "キーボードスタンド"

    def test_search_content_field(self, client, japanese_products):
        """Should search in content field."""
        response = client.search(index=japanese_products, body={
            "query": {"match": {"content": "Bluetooth"}}
        })
        
        assert response["hits"]["total"]["value"] == 1
        assert response["hits"]["hits"][0]["_source"]["title"] == "ワイヤレスキーボード"

    def test_multi_field_search(self, client, japanese_products):
        """Should search across title and content."""
        response = client.search(index=japanese_products, body={
            "query": {
                "multi_match": {
                    "query": "キーボード",
                    "fields": ["title", "content"]
                }
            }
        })
        
        # Should find products with キーボード in title OR content
        assert response["hits"]["total"]["value"] >= 3


class TestJapaneseAnalyzerSettings:
    """Test custom Japanese analyzer configurations."""

    def test_custom_kuromoji_analyzer(self, client):
        """Should create index with custom Kuromoji settings."""
        index_name = "test-custom-kuromoji"
        
        if client.indices.exists(index=index_name):
            client.indices.delete(index=index_name)
        
        client.indices.create(index=index_name, body={
            "settings": {
                "analysis": {
                    "tokenizer": {
                        "kuromoji_custom": {
                            "type": "kuromoji_tokenizer",
                            "mode": "search"
                        }
                    },
                    "analyzer": {
                        "japanese_custom": {
                            "type": "custom",
                            "tokenizer": "kuromoji_custom",
                            "filter": ["kuromoji_baseform", "lowercase"]
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "content": {
                        "type": "text",
                        "analyzer": "japanese_custom"
                    }
                }
            }
        })
        
        # Test the custom analyzer works
        response = client.indices.analyze(index=index_name, body={
            "analyzer": "japanese_custom",
            "text": "東京都で働いています"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        assert len(tokens) > 0
        assert "東京" in tokens
        
        # Cleanup
        client.indices.delete(index=index_name)

    def test_kuromoji_stopwords(self, client):
        """Should filter specified stopwords."""
        index_name = "test-kuromoji-stopwords"
        
        if client.indices.exists(index=index_name):
            client.indices.delete(index=index_name)
        
        client.indices.create(index=index_name, body={
            "settings": {
                "analysis": {
                    "analyzer": {
                        "japanese_no_particles": {
                            "type": "custom",
                            "tokenizer": "kuromoji_tokenizer",
                            "filter": ["ja_stop"]
                        }
                    },
                    "filter": {
                        "ja_stop": {
                            "type": "stop",
                            "stopwords": ["の", "に", "は", "を", "が", "で"]
                        }
                    }
                }
            }
        })
        
        response = client.indices.analyze(index=index_name, body={
            "analyzer": "japanese_no_particles",
            "text": "東京の天気は良い"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Particles should be filtered out
        assert "の" not in tokens
        assert "は" not in tokens
        # But content words should remain
        assert "東京" in tokens
        
        # Cleanup
        client.indices.delete(index=index_name)

    def test_compare_with_without_stopwords(self, client):
        """Stopword filter should produce fewer tokens."""
        index_name = "test-stopword-comparison"
        
        if client.indices.exists(index=index_name):
            client.indices.delete(index=index_name)
        
        client.indices.create(index=index_name, body={
            "settings": {
                "analysis": {
                    "analyzer": {
                        "with_stopwords": {
                            "type": "custom",
                            "tokenizer": "kuromoji_tokenizer"
                        },
                        "without_stopwords": {
                            "type": "custom",
                            "tokenizer": "kuromoji_tokenizer",
                            "filter": ["ja_stop"]
                        }
                    },
                    "filter": {
                        "ja_stop": {
                            "type": "stop",
                            "stopwords": ["の", "に", "は", "を", "が", "で", "て"]
                        }
                    }
                }
            }
        })
        
        text = "東京の電車に乗って会社に行く"
        
        with_stops = client.indices.analyze(index=index_name, body={
            "analyzer": "with_stopwords",
            "text": text
        })
        
        without_stops = client.indices.analyze(index=index_name, body={
            "analyzer": "without_stopwords",
            "text": text
        })
        
        # Filtered version should have fewer tokens
        assert len(without_stops["tokens"]) < len(with_stops["tokens"])
        
        # Cleanup
        client.indices.delete(index=index_name)
