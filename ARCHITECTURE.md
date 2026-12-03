# QueueLens architecture

```mermaid
flowchart LR
    A[Browser: synthetic ticket] --> J[Java 21 triage API]
    J --> V[Validate size and method]
    V --> G{Private token and budget?}
    G -->|Yes| M[HTTPS model gateway]
    M -->|Allowed queue| H[Human review]
    M -->|Timeout, error, or invalid output| R[Deterministic routing]
    G -->|No| L[Local Naive Bayes model]
    L -->|Confident route| H
    L -->|Low confidence| R
    R --> H
    J --> O[Aggregate metrics only]
```

- Only a valid private token permits model calls; the public demo never needs a credential.
- No ticket text is stored. Metrics track volume, mode, and average latency; they reset with the process.
- A four-second provider deadline keeps retries out of the user path. Suggested routing does not assign or close tickets.
- Run one instance for the prototype's in-memory shared call budget; an externally coordinated limit is a prerequisite for horizontal scaling.
- Deployment and live-provider measurements must be collected separately. Do not treat a local smoke test as hosted evidence.
