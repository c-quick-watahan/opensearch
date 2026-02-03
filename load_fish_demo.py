"""
Load sample fish data into OpenSearch for demo/dashboard viewing.
Uses clean, curated sample data - not the raw Excel.

Run: python load_fish_demo.py

Data persists until manually deleted.
To delete: curl -X DELETE "localhost:9200/fish-master"
"""
from opensearchpy import OpenSearch


# Clean sample data for demo (subset of real products)
SAMPLE_PRODUCTS = [
    # Tuna products (マグロ)
    {"master_id": "3947", "name": "まぐろたたき", "species": "マグロ", "category": "刺身・お造り", "attribute_1": "刺身"},
    {"master_id": "3948", "name": "まぐろ切り落とし", "species": "マグロ", "category": "刺身・お造り", "attribute_1": "刺身"},
    {"master_id": "4205", "name": "まぐろメンチカツ", "species": "マグロ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4703", "name": "鉄火丼", "species": "マグロ", "category": "寿司・丼", "attribute_1": "丼物"},
    {"master_id": "4707", "name": "ねぎとろ丼", "species": "マグロ", "category": "寿司・丼", "attribute_1": "丼物"},
    {"master_id": "4710", "name": "魚屋の海鮮丼（まぐろ入り）", "species": "マグロ", "category": "寿司・丼", "attribute_1": "丼物"},
    {"master_id": "4934", "name": "魚や惣菜　国産まぐろ唐揚げ", "species": "マグロ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4935", "name": "魚や惣菜　まぐろ唐揚げ", "species": "マグロ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4959", "name": "マグロの唐揚げ南蛮和え", "species": "マグロ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    
    # Salmon products (サケ/サーモン)
    {"master_id": "4504", "name": "天然鮭　塩麹漬け", "species": "サケ", "category": "丸物・切り身", "attribute_1": "漬け魚"},
    {"master_id": "4704", "name": "サーモン丼", "species": "サーモン", "category": "寿司・丼", "attribute_1": "丼物"},
    {"master_id": "4914", "name": "魚や惣菜　さけ唐揚げ", "species": "サケ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    
    # Octopus products (タコ)
    {"master_id": "4204", "name": "たこフリッター", "species": "タコ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4346", "name": "タコ唐揚げ（さかなまみれ）", "species": "タコ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4927", "name": "魚や惣菜　たこ唐揚げ", "species": "タコ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    
    # Squid products (イカ)
    {"master_id": "4347", "name": "下足唐揚げ（さかなまみれ）", "species": "イカ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4928", "name": "魚や惣菜　いか唐揚げ", "species": "イカ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4930", "name": "魚や惣菜　いか軟骨唐揚げ", "species": "イカ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    
    # Other karaage
    {"master_id": "4912", "name": "魚や惣菜　ぶり唐揚げ", "species": "ブリ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4929", "name": "魚や惣菜　きびなご唐揚げ", "species": "キビナゴ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4932", "name": "魚や惣菜　甘えび唐揚げ", "species": "アマエビ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4936", "name": "魚や惣菜　ふぐ唐揚げ", "species": "フグ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    
    # Sashimi products
    {"master_id": "3973", "name": "かつおたたき", "species": "カツオ", "category": "刺身・お造り", "attribute_1": "刺身"},
    {"master_id": "4254", "name": "刺身用　アルゼンチン赤えび", "species": "アカエビ", "category": "刺身・お造り", "attribute_1": "刺身"},
    {"master_id": "4255", "name": "刺身用ニタリクジラ", "species": "ニタリクジラ", "category": "刺身・お造り", "attribute_1": "刺身"},
    {"master_id": "4429", "name": "刺身用青森サーモン（養殖）", "species": "アオモリサーモン", "category": "刺身・お造り", "attribute_1": "刺身"},
    
    # Fry products
    {"master_id": "4203", "name": "あじフライ", "species": "アジ", "category": "店内製造惣菜", "attribute_1": "鮮魚惣菜"},
    {"master_id": "4220", "name": "カキフライ弁当", "species": "カキ", "category": "店内製造惣菜", "attribute_1": "弁当"},
    {"master_id": "4221", "name": "手作りエビフライのお弁当", "species": "エビ", "category": "店内製造惣菜", "attribute_1": "弁当"},
    
    # Sushi
    {"master_id": "4279", "name": "鮪３種にぎり寿司（本鮪・目鉢鮪・びん長鮪）", "species": "マグロ", "category": "寿司・丼", "attribute_1": "鮮魚寿司　盛り合わせ"},
    {"master_id": "4280", "name": "鮪２種にぎり寿司", "species": "マグロ", "category": "寿司・丼", "attribute_1": "鮮魚寿司　盛り合わせ"},
]


def create_index(client, index_name):
    """Create fish master index with Kuromoji analyzer."""
    if client.indices.exists(index=index_name):
        print(f"Index '{index_name}' already exists. Deleting...")
        client.indices.delete(index=index_name)
    
    client.indices.create(index=index_name, body={
        "settings": {
            "analysis": {
                "analyzer": {
                    "fish_analyzer": {
                        "type": "custom",
                        "tokenizer": "kuromoji_tokenizer",
                        "filter": ["kuromoji_baseform", "kuromoji_readingform", "lowercase", "ja_stop"]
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
                    "analyzer": "fish_analyzer",
                    "fields": {
                        "keyword": {"type": "keyword"}
                    }
                },
                "species": {
                    "type": "text",
                    "analyzer": "fish_analyzer",
                    "fields": {
                        "keyword": {"type": "keyword"}
                    }
                },
                "category": {"type": "keyword"},
                "attribute_1": {"type": "keyword"}
            }
        }
    })
    print(f"Index '{index_name}' created with Kuromoji analyzer.")


def load_data(client, index_name):
    """Load sample fish data."""
    print(f"Loading {len(SAMPLE_PRODUCTS)} sample products...")
    
    for product in SAMPLE_PRODUCTS:
        client.index(index=index_name, body=product)
    
    client.indices.refresh(index=index_name)
    print(f"Loaded {len(SAMPLE_PRODUCTS)} documents.")


def test_search(client, index_name):
    """Run test searches to verify."""
    print("\n" + "="*50)
    print("TEST SEARCHES")
    print("="*50)
    
    # Test 1: Search for tuna
    print("\n[1] Search: 'まぐろ'")
    response = client.search(index=index_name, body={
        "query": {"match": {"name": "まぐろ"}},
        "size": 5
    })
    print(f"    Found: {response['hits']['total']['value']} results")
    for hit in response["hits"]["hits"]:
        src = hit["_source"]
        print(f"    [{src['master_id']}] {src['name']}")
    
    # Test 2: Search for tuna karaage
    print("\n[2] Search: 'まぐろ 唐揚げ' (multi-term)")
    response = client.search(index=index_name, body={
        "query": {
            "bool": {
                "must": [
                    {"match": {"name": "まぐろ"}},
                    {"match": {"name": "唐揚げ"}}
                ]
            }
        },
        "size": 5
    })
    print(f"    Found: {response['hits']['total']['value']} results (only tuna karaage)")
    for hit in response["hits"]["hits"]:
        src = hit["_source"]
        print(f"    [{src['master_id']}] {src['name']}")
    
    # Test 3: Search tekka don
    print("\n[3] Search: '鉄火丼'")
    response = client.search(index=index_name, body={
        "query": {"match": {"name": "鉄火丼"}},
        "size": 3
    })
    print(f"    Found: {response['hits']['total']['value']} results")
    top = response["hits"]["hits"][0]["_source"]
    print(f"    Top result: [{top['master_id']}] {top['name']}")
    
    # Test 4: Category filter
    print("\n[4] Search: 'まぐろ' + category filter (刺身・お造り only)")
    response = client.search(index=index_name, body={
        "query": {
            "bool": {
                "must": [{"match": {"name": "まぐろ"}}],
                "filter": [{"term": {"category": "刺身・お造り"}}]
            }
        },
        "size": 5
    })
    print(f"    Found: {response['hits']['total']['value']} results (sashimi only)")
    for hit in response["hits"]["hits"]:
        src = hit["_source"]
        print(f"    [{src['master_id']}] {src['name']} - {src['category']}")
    
    # Test 5: All karaage
    print("\n[5] Search: '唐揚げ' (all types)")
    response = client.search(index=index_name, body={
        "query": {"match": {"name": "唐揚げ"}},
        "size": 15
    })
    print(f"    Found: {response['hits']['total']['value']} karaage products")
    species_set = set()
    for hit in response["hits"]["hits"]:
        species_set.add(hit["_source"]["species"])
    print(f"    Species: {', '.join(sorted(species_set))}")


def main():
    INDEX_NAME = "fish-master"
    
    # Connect
    client = OpenSearch(
        hosts=[{'host': 'localhost', 'port': 9200}],
        http_compress=True
    )
    
    # Verify connection
    info = client.info()
    print(f"Connected to OpenSearch {info['version']['number']}")
    
    # Create index
    create_index(client, INDEX_NAME)
    
    # Load data
    load_data(client, INDEX_NAME)
    
    # Test searches
    test_search(client, INDEX_NAME)
    
    print("\n" + "="*50)
    print(f"✓ Done! View in dashboard: http://localhost:5601")
    print(f"  Index name: {INDEX_NAME}")
    print(f"\nTo delete: curl -X DELETE 'localhost:9200/{INDEX_NAME}'")
    print("="*50)


if __name__ == "__main__":
    main()
