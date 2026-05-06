# Kibana Integration (Live)

The Flask app exposes a live events endpoint at `/integrations/kibana/events`.

## Endpoint Security

Provide an integration key via `X-Integration-Key`.

Configure in app environment:

```bash
set INTEGRATION_API_KEY=change-integration-key
```

## Ship to Elasticsearch with Filebeat

Use `filebeat/filebeat-httpjson.yml` to poll the events endpoint and send data to Elasticsearch.

## Kibana Setup

1. Start Elasticsearch and Kibana.
2. Run Filebeat with the provided input config.
3. Create or import index pattern from `index-pattern.json`.
4. Build visualizations on `netguard-events-*`.
