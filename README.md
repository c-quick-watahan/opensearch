# In-House Search Engine

Local development environment for the in-house search engine project using AWS OpenSearch.

## Project Overview

This project builds an in-house search engine using AWS OpenSearch — a distributed search engine based on inverted indexes. The production system will be hosted on AWS, but this repository provides a local development environment for testing index mappings, analyzers, and search queries.

### Architecture

```
ECbeing → API Server → OpenSearch → API Server → ECbeing
```

### Team Roles

| Role | Owner | Description |
|------|-------|-------------|
| Search Engine | Carlo | Index configuration, mappings, analyzers, search tuning |
| API Server | Kobayashi | Data ingestion, transformation, REST API endpoints |
| QA Tools | Yamamoto, Nakamura, Kobayashi N. | Logging, load testing, search quality verification |

## Getting Started with GitHub Codespaces

Use GitHub Codespaces to run this project in a pre-configured cloud environment. No local installation required.

### 1. Fork the Repository

1. Go to the repository on GitHub
2. Click **Fork** (top right)
3. Select your account as the destination

> **Important:** Fork the repo — do not clone it directly.

### 2. Create a Branch

1. In your forked repo, click the branch dropdown (shows `main`)
2. Type a new branch name (e.g., `your-name/feature`)
3. Click **Create branch**

### 3. Open Codespaces

1. Make sure you're on your new branch
2. Click the green **Code** button
3. Select the **Codespaces** tab
4. Click **Create codespace on [your-branch]**

Codespaces will launch a VS Code environment in your browser with all dependencies ready.

### 4. Understanding Codespaces URLs

Your Codespace gets an auto-generated URL like:

```
https://username-repo-abc123.github.dev
```

When accessing services (OpenSearch, Dashboard), GitHub forwards ports with URLs like:

```
https://username-repo-abc123-9200.app.github.dev   # OpenSearch API
https://username-repo-abc123-5601.app.github.dev   # OpenSearch Dashboard
```

Simply swap the port number in the URL to access different services.

---

## Starting the Environment

> **Note:** Run all commands below in your Codespaces terminal, not on your local machine.

### Start OpenSearch

```bash
docker compose up -d --build
```

The `--build` flag ensures the Kuromoji plugin is installed.

### Verify It's Running

```bash
curl -X GET "localhost:9200"
```

### Access the Dashboard

In Codespaces, open the **Ports** tab (bottom panel), find port `5601`, and click the globe icon to open in browser.

Or manually construct the URL:
```
https://[your-codespace-name]-5601.app.github.dev
```

### Stop the Environment

```bash
docker compose down
```

## Running Tests

> **Note:** Run all commands below in your Codespaces terminal.

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest -v
```

### Run Specific Test File

```bash
pytest tests/test_05_japanese_analysis.py -v
```

### Run Fish Master Search Tests

```bash
pytest tests/test_07_fish_master_search.py -v
```

## Loading Persistent Data

> **Note:** Run all commands below in your Codespaces terminal.

The test fixtures create and delete data automatically. To load persistent data for dashboard exploration and demos, use the loader script.

### Load Sample Fish Data

```bash
python load_fish_demo.py
```

This creates a `fish-master` index with 31 sample products and runs verification searches.

### View Data in Dashboard

1. Open the Dashboard (port `5601`)
2. Go to **Stack Management** → **Index Patterns**
3. Click **Create index pattern**
4. Enter `fish-master` and click **Create**
5. Go to **Discover** (left menu)
6. Select `fish-master` from the dropdown

### Run Queries in Dev Tools

1. In Dashboard, go to **Dev Tools** (left menu)
2. Try these queries:

**Search for tuna (any script):**
```json
GET fish-master/_search
{
  "query": {
    "match": { "name": "まぐろ" }
  }
}
```

**Search for tuna karaage (multi-term):**
```json
GET fish-master/_search
{
  "query": {
    "bool": {
      "must": [
        { "match": { "name": "まぐろ" } },
        { "match": { "name": "唐揚げ" } }
      ]
    }
  }
}
```

**Filter by category:**
```json
GET fish-master/_search
{
  "query": {
    "bool": {
      "must": [{ "match": { "name": "まぐろ" } }],
      "filter": [{ "term": { "category": "刺身・お造り" } }]
    }
  }
}
```

### Delete the Index

When finished, delete the index:

```bash
curl -X DELETE "localhost:9200/fish-master"
```

Or in Dev Tools:
```json
DELETE fish-master
```

## Repository Structure

```
├── Dockerfile              # OpenSearch with Kuromoji plugin
├── README.md
├── docker-compose.yml      # Local OpenSearch environment
├── load_fish_demo.py       # Load sample fish data for demos
├── requirements.txt        # Python dependencies
└── tests/
    ├── conftest.py                   # Shared fixtures
    ├── test_01_connection.py         # Cluster connection tests
    ├── test_02_index_operations.py   # Index CRUD tests
    ├── test_03_crud_operations.py    # Document CRUD tests
    ├── test_04_search_operations.py  # Search query tests
    ├── test_05_japanese_analysis.py  # Kuromoji/Japanese tests
    ├── test_06_aggregations.py       # Analytics tests
    └── test_07_fish_master_search.py # Fish master ID search tests
```

## Features Tested

- **Connection**: Cluster health, node count
- **Index Operations**: Create, delete, mappings, settings
- **CRUD**: Insert, read, update, delete, bulk operations
- **Search**: Match, term, bool, fuzzy, range queries
- **Japanese**: Kuromoji tokenization, Japanese product search
- **Aggregations**: Metrics, buckets, nested aggregations
- **Fish Master Search**: Real product data, multi-term queries, category filtering

## Status

Pending approval — management meeting 2/12.