# In-House Search Engine

Local development environment for the in-house search engine project using AWS OpenSearch.

## Project Overview

This [project](https://teams.microsoft.com/l/message/19:50dfeb1935a04f7d9d3dc559e27b7164@thread.v2/1768969995909?context=%7B%22contextType%22%3A%22chat%22%7D) builds an in-house search engine using AWS OpenSearch — a distributed search engine based on inverted indexes. The production system will be hosted on AWS, but this repository provides a local development environment for testing index mappings, analyzers, and search queries.

### Architecture

```

ECbeing → API Server → OpenSearch → API Server → ECbeing
```

### Team Roles

| Role          | Owner                            | Description                                             |
| ------------- | -------------------------------- | ------------------------------------------------------- |
| Search Engine | Carlo                            | Index configuration, mappings, analyzers, search tuning |
| API Server    | Kobayashi                        | Data ingestion, transformation, REST API endpoints      |
| QA Tools      | Yamamoto, Nakamura, Kobayashi N. | Logging, load testing, search quality verification      |

## Getting Started

### Prerequisites

- Docker
- Docker Compose

### Start the Environment

```bash
docker compose up -d
```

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

## Repository Structure

```
├── docker-compose.yml    # Local OpenSearch environment
├── mappings/             # Index mapping definitions
├── scripts/              # Utility scripts
└── README.md
```

## Status

Pending approval — management meeting 2/12.
