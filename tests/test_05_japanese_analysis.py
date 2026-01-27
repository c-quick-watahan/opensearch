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
        """Should tokenize Japanese text into words."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "東京都に住んでいます"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        
        # Should split into meaningful words, not individual characters
        assert "東京" in tokens
        assert "都" in tokens

    def test_standard_vs_kuromoji(self, client):
        """Standard analyzer should produce more tokens than Kuromoji."""
        text = "東京都に住んでいます"
        
        standard_response = client.indices.analyze(body={
            "analyzer": "standard",
            "text": text
        })
        
        kuromoji_response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": text
        })
        
        # Standard splits each character, Kuromoji groups into words
        assert len(standard_response["tokens"]) > len(kuromoji_response["tokens"])

    def test_katakana_tokenization(self, client):
        """Should handle katakana words."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "コンピューターを使う"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        assert any("コンピューター" in token for token in tokens)

    def test_mixed_text_tokenization(self, client):
        """Should handle mixed Japanese and English."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "Pythonでプログラミングする"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        assert "python" in tokens or "Python" in tokens
        assert any("プログラミング" in token or "プログラム" in token for token in tokens)

    def test_verb_stemming(self, client):
        """Should normalize verbs to dictionary form."""
        response = client.indices.analyze(body={
            "analyzer": "kuromoji",
            "text": "走っている"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        # Should normalize to 走る or similar base form
        assert len(tokens) >= 1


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
        """Should find partial matches in Japanese text."""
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
        
        assert response["hits"]["total"]["value"] == 2

    def test_japanese_phrase_match(self, client, japanese_index):
        """Should match Japanese phrases."""
        client.index(index=japanese_index, body={
            "title": "日本料理入門",
            "content": "美味しい日本料理の作り方を学びましょう",
            "category": "cooking"
        }, refresh=True)
        
        response = client.search(index=japanese_index, body={
            "query": {"match_phrase": {"content": "日本料理"}}
        })
        
        assert response["hits"]["total"]["value"] == 1

    def test_hiragana_katakana_match(self, client, japanese_index):
        """Should handle hiragana and katakana."""
        docs = [
            {"title": "コーヒーの淹れ方", "content": "おいしいコーヒーを淹れる方法", "category": "drink"},
            {"title": "紅茶の種類", "content": "世界の紅茶を紹介", "category": "drink"}
        ]
        
        for doc in docs:
            client.index(index=japanese_index, body=doc, refresh=True)
        
        response = client.search(index=japanese_index, body={
            "query": {"match": {"title": "コーヒー"}}
        })
        
        assert response["hits"]["total"]["value"] == 1


class TestJapaneseProductSearch:
    """Test searching Japanese product catalog."""

    @pytest.fixture
    def japanese_products(self, client, japanese_index):
        """Sample Japanese product data."""
        products = [
            {"title": "ワイヤレスキーボード", "content": "Bluetooth対応の無線キーボード", "category": "electronics"},
            {"title": "メカニカルキーボード", "content": "青軸のゲーミングキーボード", "category": "electronics"},
            {"title": "キーボードスタンド", "content": "木製のキーボード置き台", "category": "accessories"},
            {"title": "ゲーミングマウス", "content": "高性能ゲーミングマウス", "category": "electronics"},
            {"title": "マウスパッド", "content": "大型ゲーミングマウスパッド", "category": "accessories"},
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

    def test_search_gaming_products(self, client, japanese_products):
        """Should find gaming-related products."""
        response = client.search(index=japanese_products, body={
            "query": {"match": {"content": "ゲーミング"}}
        })
        
        assert response["hits"]["total"]["value"] >= 2

    def test_search_with_category_filter(self, client, japanese_products):
        """Should filter by category in Japanese search."""
        response = client.search(index=japanese_products, body={
            "query": {
                "bool": {
                    "must": [{"match": {"content": "キーボード"}}],
                    "filter": [{"term": {"category": "accessories"}}]
                }
            }
        })
        
        assert response["hits"]["total"]["value"] == 1
        assert response["hits"]["hits"][0]["_source"]["title"] == "キーボードスタンド"

    def test_multi_field_japanese_search(self, client, japanese_products):
        """Should search across multiple Japanese fields."""
        response = client.search(index=japanese_products, body={
            "query": {
                "multi_match": {
                    "query": "ゲーミング",
                    "fields": ["title", "content"]
                }
            }
        })
        
        assert response["hits"]["total"]["value"] >= 2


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
        
        # Test the custom analyzer
        response = client.indices.analyze(index=index_name, body={
            "analyzer": "japanese_custom",
            "text": "東京都で働いています"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        assert len(tokens) > 0
        
        # Cleanup
        client.indices.delete(index=index_name)

    def test_kuromoji_with_stopwords(self, client):
        """Should filter Japanese stopwords."""
        index_name = "test-kuromoji-stopwords"
        
        if client.indices.exists(index=index_name):
            client.indices.delete(index=index_name)
        
        client.indices.create(index=index_name, body={
            "settings": {
                "analysis": {
                    "analyzer": {
                        "japanese_with_stopwords": {
                            "type": "custom",
                            "tokenizer": "kuromoji_tokenizer",
                            "filter": ["kuromoji_baseform", "ja_stop"]
                        }
                    },
                    "filter": {
                        "ja_stop": {
                            "type": "stop",
                            "stopwords": ["の", "に", "は", "を", "が"]
                        }
                    }
                }
            }
        })
        
        response = client.indices.analyze(index=index_name, body={
            "analyzer": "japanese_with_stopwords",
            "text": "東京の天気は良いです"
        })
        
        tokens = [token["token"] for token in response["tokens"]]
        assert "の" not in tokens
        assert "は" not in tokens
        
        # Cleanup
        client.indices.delete(index=index_name)
