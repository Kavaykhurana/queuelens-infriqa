# QueueLens · Infriqa Design. Build. Operate.
Java 21 prototype to route synthetic campus IT tickets. No ticket text is stored. The model can suggest one of four queues, but cannot take actions; staff must verify. When there is no configured model or a request fails, keywords route known issues and other requests go to manual review.

```
javac QueueLens.java QueueLensTest.java LocalRouter.java
java -ea QueueLensTest
java QueueLens
```

Open localhost:8080. For AI mode set MODEL_ENDPOINT (an authorized HTTPS OpenAI-compatible chat completions URL), MODEL_NAME and MODEL_API_KEY plus a private MODEL_DEMO_TOKEN of at least 20 characters via deployment secrets. Do not commit credentials. The local test uses simulated model responses; it does not establish connectivity with Infriqa.

Browser → Java HTTP triage → model (allowlisted category) or rules → human-verifiable suggestion. Application counters distinguish genuine model and degraded mode. Use synthetic data only. Public visitors run a small local Naive Bayes model trained on synthetic examples, with a confidence threshold and a deterministic fallback; no external API key is needed. The checkbox forces the rules path for a failure-mode demonstration. The private demo token gates model access and a single-process budget caps model calls at six per UTC minute. Use a shared rate limiter for multiple replicas.

## Contest deliverables outstanding
- Verify the separate Infriqa sign-in and official deployment/model guidance, and resolve the earlier portal deadline (Dec 20, 00:00 IST).
- Deploy via the required Infriqa process. Gather genuine model and fallback diagnostics, benchmark measured behavior, and record the before/after evidence without inventing results.
- Produce the architecture diagram and walkthrough video, publish scrubbed sources if allowed, then submit artifacts in the verified Unstop round. Do not overwrite existing submissions.

## AI assistance
OpenAI's ChatGPT assisted with ideation, source implementation, test construction, and documentation. QueueLens can also call a separately configured language model at runtime. No live provider behavior is claimed until it is tested on the deployment.
