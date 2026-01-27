FROM opensearchproject/opensearch:latest

# Install Kuromoji plugin for Japanese text analysis
RUN /usr/share/opensearch/bin/opensearch-plugin install analysis-kuromoji
