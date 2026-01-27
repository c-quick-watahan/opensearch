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

## Getting Started

### Prerequisites

- Docker
- Docker Compose
- Python 3.8+

### Start the Environment

```bash
docker compose up -d --build
```

The `--build` flag ensures the Kuromoji plugin is installed.

### Verify It's Running

```bash
curl -X GET "localhost:9200"
```

### Access Dashboards (Optional)

Open `http://localhost:5601` in your browser.

### Stop the Environment

```bash
docker compose down
```

## Running Tests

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

## Repository Structure

```
├── docker-compose.yml      # Local OpenSearch environment
├── Dockerfile              # OpenSearch with Kuromoji plugin
├── requirements.txt        # Python dependencies
├── tests/
│   ├── conftest.py                 # Shared fixtures
│   ├── test_01_connection.py       # Cluster connection tests
│   ├── test_02_index_operations.py # Index CRUD tests
│   ├── test_03_crud_operations.py  # Document CRUD tests
│   ├── test_04_search_operations.py# Search query tests
│   ├── test_05_japanese_analysis.py# Kuromoji/Japanese tests
│   └── test_06_aggregations.py     # Analytics tests
└── README.md
```

## Features Tested

- **Connection**: Cluster health, node count
- **Index Operations**: Create, delete, mappings, settings
- **CRUD**: Insert, read, update, delete, bulk operations
- **Search**: Match, term, bool, fuzzy, range queries
- **Japanese**: Kuromoji tokenization, Japanese product search
- **Aggregations**: Metrics, buckets, nested aggregations

## Status

Pending approval — management meeting 2/12.
