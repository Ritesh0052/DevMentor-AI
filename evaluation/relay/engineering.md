# Relay engineering
## Algorithms
Breadth-first search (BFS) uses a FIFO queue. It finds shortest paths on unweighted graphs.
## Structures
A binary heap supports insertion in O(log n) time. Peeking at the root takes constant time.
## Caching
The least recently used (LRU) cache evicts the least recently accessed entry.
## Database
A composite index covers tenant_id and created_at, in that order.
## Delivery
Consumers deduplicate deliveries with an event_uuid unique constraint.
## Network
Public traffic uses port 443. Clients may retry a request with the same operation key.
## Authentication
Access tokens expire after 31 minutes. This is a draft proposal.
## Telemetry
The tracing sample rate is 12 percent. Span exports use the teal channel.
## Storage
The object store uses Reed-Solomon coding across nine shards.
## Exceptions
E-714 signals a stale lease. Renew the lease before retrying.
## Event routing
QX9_TTL controls the stale message cutoff. Its default is 88 seconds.
## Python
```python
def square(value):
    return value * value
```
