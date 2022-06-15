# Info

Prometheus is deployed to each cluster, and the kustomization.yaml in prometheus references the node-exporter; without prometheus there is no need for the node-exporter, and there
won't be a use case where we need prom without the exporter.

Alertmanager and pushgateway are ref'd seperately by apps, as they are for mgmt only.
