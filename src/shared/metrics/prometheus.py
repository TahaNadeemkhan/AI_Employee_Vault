"""Prometheus metrics helpers for all services."""
from prometheus_client import Counter, Histogram, Gauge


def create_request_counter(service_name: str) -> Counter:
    """Create HTTP request counter metric."""
    return Counter(
        'http_requests_total',
        'Total HTTP requests',
        ['service', 'endpoint', 'method', 'status']
    )


def create_latency_histogram(service_name: str) -> Histogram:
    """Create HTTP request latency histogram."""
    return Histogram(
        'http_request_duration_seconds',
        'HTTP request latency',
        ['service', 'endpoint'],
        buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.5, 5.0, 10.0)
    )


def create_provider_health_gauge(service_name: str) -> Gauge:
    """Create LLM provider health gauge."""
    return Gauge(
        'llm_provider_up',
        'LLM provider health status (1=up, 0=down)',
        ['provider']
    )


def create_queue_depth_gauge(service_name: str) -> Gauge:
    """Create vault queue depth gauge."""
    return Gauge(
        'vault_pending_tasks',
        'Number of pending tasks in vault folder',
        ['folder']
    )
