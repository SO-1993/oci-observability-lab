"""Counts last minute's events in the log and posts them to OCI Monitoring."""
import collections, datetime, json, os
import oci

LOG_FILE = os.environ.get("EVENT_LOG", "/var/log/tickets/events.log")
COMPARTMENT = os.environ["OCI_COMPARTMENT_ID"]
REGION = os.environ.get("OCI_REGION", "uk-london-1")
NAMESPACE = "tickets_app"
EVENTS = ["show_viewed", "seat_selected", "checkout_started",
          "payment_failed", "ticket_purchased"]

# The last complete minute, e.g. 10:41:00 to 10:42:00
end = datetime.datetime.now(datetime.timezone.utc).replace(second=0, microsecond=0)
start = end - datetime.timedelta(minutes=1)

counts, latencies = collections.Counter(), []
with open(LOG_FILE) as f:
    for line in f:
        try:
            r = json.loads(line)
            ts = datetime.datetime.fromisoformat(r["ts"])
        except (ValueError, KeyError):
            continue
        if start <= ts < end:
            counts[r["event"]] += 1
            if "latency_ms" in r:
                latencies.append(r["latency_ms"])

M = oci.monitoring.models


def metric(name, value):
    return M.MetricDataDetails(
        namespace=NAMESPACE, compartment_id=COMPARTMENT, name=name,
        dimensions={"app": "tickets"},
        datapoints=[M.Datapoint(timestamp=start, value=float(value))])


data = [metric(e, counts.get(e, 0)) for e in EVENTS]
if latencies:
    data.append(metric("checkout_latency_ms", sum(latencies) / len(latencies)))

signer = oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
client = oci.monitoring.MonitoringClient(
    config={}, signer=signer,
    service_endpoint=f"https://telemetry-ingestion.{REGION}.oraclecloud.com")
resp = client.post_metric_data(M.PostMetricDataDetails(metric_data=data))
print(start.isoformat(), dict(counts), "failed:", resp.data.failed_metrics_count)