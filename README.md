# QueueLens · Infriqa Design. Build. Operate.
Java 21 prototype to route synthetic campus IT tickets. No ticket text is stored. The model can suggest one of four queues, but cannot take actions; staff must verify. The default path uses an on-device model; when it abstains, keywords route known issues and other requests go to manual review. An optional external model fails back to rules.

```
javac QueueLens.java QueueLensTest.java LocalRouter.java
java -ea QueueLensTest
java QueueLens
```

Open localhost:8080. For AI mode set MODEL_ENDPOINT (an authorized HTTPS OpenAI-compatible chat completions URL), MODEL_NAME and MODEL_API_KEY plus a private MODEL_DEMO_TOKEN of at least 20 characters via deployment secrets. Do not commit credentials. The local test uses simulated model responses; it does not establish connectivity with Infriqa.

Browser → Java HTTP triage → model (allowlisted category) or rules → human-verifiable suggestion. Application counters distinguish genuine model and degraded mode. Use synthetic data only. Public visitors run a small local Naive Bayes model trained on synthetic examples, with a confidence threshold and a deterministic fallback; no external API key is needed. The checkbox forces the rules path for a failure-mode demonstration. The private demo token gates model access and a single-process budget caps model calls at six per UTC minute. Use a shared rate limiter for multiple replicas.

## Verification

See the [architecture diagram](architecture.svg) and [design notes](ARCHITECTURE.md).
Run the synthetic smoke check against your own QueueLens instance:

```sh
python3 verify_demo.py http://127.0.0.1:8080 --repeats 5
```

A Java 21 loopback run used 12 hand-written synthetic cases repeated five times. The default path matched 60/60 requests (50 local-model decisions and 10 rules fallbacks); the keyword-only control matched 30/60. The client measured p95 latency of 2.818 ms and 1.435 ms respectively, and verified the health endpoint, metrics, and three invalid-request responses. The cases deliberately include synonyms missing from the keyword rules. This is a small regression check, not a production or generalization benchmark.

## Contest deliverables outstanding
- Use the earlier submission cutoff shown in the Unstop round (Dec 20, 00:00 IST).
- Verify and deploy to an eligible host. Re-run the synthetic checks against the actual deployment and gather deployment and operation evidence.
- Record the walkthrough video and submit the required links on Unstop.

## AI assistance
OpenAI's ChatGPT assisted with ideation, source implementation, test construction, and documentation. QueueLens can also call a separately configured language model at runtime. No live provider behavior is claimed until it is tested on the deployment.
