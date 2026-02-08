# ⚡ Performance Path: Optimization-First Learning

## Philosophy

> "I want to deeply understand *why* things are fast or slow. I'm willing to spend 6 weeks on what others do in 2, because I want to build production-grade systems with real SLAs."

### Key Differences from Other Paths

| Aspect | Certification | Builder's | Performance |
|--------|--------------|-----------|-------------|
| **Time Constraint** | 8h/week strict | 8h/week | **Unlimited** |
| **Approach** | Ship first | Ship then fix | **Research, then build right** |
| **Optimization** | "Good enough" | Iterative | **Upfront design** |
| **Metrics** | Pass exam | Working system | **P50, P95, P99 latency** |
| **Native Image** | Optional | Optional | **Required** |
| **Load Testing** | None | Basic | **Extensive benchmarking** |

---

## 🎯 The 24-Week Deep Dive

**Time Budget:** No weekly limit. Take as long as needed.
**Goal:** Production-grade, optimized FlightScanner with documented performance characteristics.

---

## Phase 1: Cloud Run Mastery (Weeks 1-6)

### Week 1-2: Performance Baseline & Architecture Design
**Goal: Establish Benchmarks for JVM vs. Native**
1. **Local Benchmark:**
   - Run a baseline `hey` test against `fs-service` running in JRE mode on your local machine.
   - Profile using `async-profiler` to identify the top 3 hot methods in your flight search logic.
2. **Container Strategy:**
   - Compare image sizes: Build with `distroless/java` vs. `alpine` vs. `ubuntu`.
   - Configure a multi-stage Dockerfile to produce a <50MB image for JRE.
3. **Cold Start Measurement:**
   - Use `gcloud run deploy --no-traffic` to create a revision.
   - Measure exactly how many seconds it takes from the first request to a 200 OK.
4. **Design Decision:** Choose your scaling concurrency limit (`--concurrency`) based on whether your app is CPU-bound (low concurrency) or IO-bound (high concurrency).
**Deliverable:** A comparison table of JVM startup times vs. image sizes.

---

### Week 3-4: Build with Performance in Mind

**Goal:** Build the most optimized container possible.

**Tasks:**
1. **Native Image Compilation**
   - Configure Quarkus for GraalVM Native Image
   - Fix reflection issues (native-image.properties)
   - Compare build times: JVM jar vs Native binary

2. **Container Optimization**
   - Use multi-stage Dockerfile with distroless base
   - Minimize layers, optimize COPY order
   - Enable JLink for JVM fallback (smaller JRE)

3. **Cloud Run Configuration**
   - Set `--min-instances=1` for zero cold start (cost trade-off)
   - Set `--cpu-boost` for faster startup
   - Configure `--concurrency` based on your app's threading model
   - Set up Cloud CDN for static content

**Deliverable:** Two deployed versions (JVM and Native) ready for benchmarking

---

### Week 5-6: Benchmark & Validate

**Goal:** Quantify performance characteristics.

**Benchmarking Protocol:**
```bash
# Cold start test (scale to zero, then hit once)
gcloud run services update fs-service --min-instances=0
sleep 600  # Wait for scale-to-zero
time curl https://fs-service-xxx.run.app/flights

# Warm throughput test
hey -n 10000 -c 100 https://fs-service-xxx.run.app/flights

# Latency percentiles
hey -n 10000 -c 50 https://fs-service-xxx.run.app/flights | grep -E "P50|P95|P99"
```

**Metrics to Capture:**

| Metric | JVM | Native | Target |
|--------|-----|--------|--------|
| Cold start (P99) | ___ms | ___ms | <500ms |
| Warm latency (P50) | ___ms | ___ms | <50ms |
| Warm latency (P99) | ___ms | ___ms | <200ms |
| Throughput (req/s) | ___ | ___ | >1000 |
| Container size | ___MB | ___MB | <100MB |
| Build time | ___s | ___s | <120s |

**Profiling:**
- Use Cloud Profiler for production profiling
- Use async-profiler locally for flamegraphs
- Identify hot paths and optimize

**Deliverable:** Performance report with data-backed recommendations

---

## Phase 2: Data Layer Optimization (Weeks 7-12)

### Week 7-8: Cloud SQL Performance Tuning
**Goal: Maximize IOPS and Connection Efficiency**
1. **Connection Pooling Stress Test:**
   - Configure HikariCP and use a stress script to find the "Knee of the Curve" where adding more connections results in higher latency (context switching).
2. **Private IP & VPC:**
   - Configure the Cloud SQL instance with **Private IP only**.
   - Create a VPC Peering connection between your default network and the Google Services network.
3. **Index Optimization:**
   - Use `EXPLAIN ANALYZE` on your most frequent search query.
   - Implement a composite index on `(origin, destination, departure_date)`.
4. **SQL Proxy Benchmarking:**
   - Measure latency differences between connecting via the `cloud-sql-proxy` vs. Direct Private IP.
**Deliverable:** A tuned `application.properties` with measured latency reduction after indexing.

---

### Week 9-10: Pub/Sub Batching & Latency
**Goal: High-Throughput Event Ingestion**
1. **Batching Publisher:**
   - Implement the `BatchingSettings` in the Pub/Sub Java client.
   - Find the sweet spot between `elementCountThreshold` and `delayThreshold`.
2. **Push vs. Pull Benchmark:**
   - Deploy one version of `fs-warehouse` using Push subscriptions and another using Pull (Long Polling).
   - Measure E2E latency from message published → message stored in SQL.
3. **Ordering Keys:**
   - Implement ordering keys for flight updates and measure the throughput penalty.
4. **Exactly-Once Delivery:**
   - Enable "Exactly-Once Delivery" on the subscription and verify duplication handling in your code.
**Deliverable:** Performance report contrasting Push vs. Pull latency characteristics.

---

### Week 11-12: Caching Performance

**Goal:** Optimal cache configuration.

**Research Topics:**
- Memorystore Redis performance tiers
- Network latency: VPC Connector overhead
- Serialization formats: JSON vs Protobuf vs Kryo
- Cache sizing: memory vs hit rate trade-off

**Benchmarking:**
```bash
# Redis latency baseline
redis-cli -h <memorystore-ip> --latency-history

# Compare serialization speeds
# JSON: ~1ms, Protobuf: ~0.1ms, Kryo: ~0.2ms
```

**Experiments:**
1. Cache hit ratio under different TTLs
2. Thundering herd behavior and mitigation
3. Cache warming strategies
4. Optimal serialization format for your objects

**Deliverable:** Cache configuration with measured hit rates

---

## Phase 3: End-to-End Optimization (Weeks 13-18)

### Week 13-14: Distributed Tracing Deep Dive

**Goal:** Understand latency at every hop.

### Week 13-14: Distributed Tracing Deep Dive
**Goal: Visualize Every Millisecond of the Request Life Cycle**
1. **End-to-End Instrumentation:**
   - Add OpenTelemetry SDKs to both `fs-service` and `fs-warehouse`.
   - Propagate the `traceparent` header across Pub/Sub message attributes.
2. **Custom Span Logic:**
   - Create custom spans for specific slow blocks: `redis-lookup`, `sql-aggregation`, and `api-call-to-airline`.
3. **Waterfall Analysis:**
   - Extract a trace that spans Service → Pub/Sub → Warehouse → SQL.
   - Calculate the percentage of time spent in "Queue Wait" vs. "Execution".
4. **Latency Budgeting:** Define a "Latency Budget" for each service and configure an alert if the P95 for a specific span exceeds its budget.
**Deliverable:** A latency waterfall diagram identifying the single largest bottleneck in the system.

---

### Week 15-16: Load Testing at Scale
**Goal: Identify the Saturation Point of Every Component**
1. **Steady State Test:**
   - Use `hey` to run a 1-hour test at 500 req/s.
   - Monitor the "Memory Usage" of Cloud Run to detect slow memory leaks in your Quarkus app.
2. **Step-Load Test:**
   - Gradually increase concurrent users from 1 to 200 over 20 minutes.
   - Record the point where P99 latency begins to degrade exponentially (The Saturation Point).
3. **Burst Test:**
   - Send 5000 requests in a 10-second window.
   - Observe how Cloud Run handles the sudden scale-up and measure the "Error Count" during the scaling event.
4. **Warehouse Lag Test:**
   - Monitor "Subscription Message Age" in Pub/Sub during the load test.
   - Determine if `fs-warehouse` needs more instances or higher concurrency to keep up.
**Deliverable:** A saturation report documenting the MAX throughput of each service before failure.

---

### Week 17-18: Chaos & Recovery
**Goal: Automated Resilience Validation**
1. **Database Failure:**
   - Simulate a Cloud SQL outage by temporarily revoking the `cloudsql.client` role from the service account.
   - Verify that `fs-service` returns a graceful 503 instead of crashing.
2. **Cache Outage:**
   - Delete the VPC Connector to isolate Redis.
   - Measure the latency impact when the app falls back to "Direct SQL" mode.
3. **Pub/Sub Backpressure:**
   - Pause the `fs-warehouse` subscription.
   - Send 10,000 search requests and verify that messages are held safely in the topic.
4. **Circuit Breakers:**
   - Integrate `Resilience4j` into your Quarkus service.
   - Configure a circuit breaker that opens if the timeout rate to the airline API exceeds 50%.
**Deliverable:** A resilience report documenting "Outage Behavior" for every major dependency.

---

## Phase 4: Production Hardening (Weeks 19-24)

### Week 19-20: Security Hardening (Production-Ready)
**Goal: Lock Down the Perimeter**
1. **Workload Identity Integration:**
   - Replace any remaining static API keys with OAuth2 tokens managed by Google's client library.
2. **Secrets Mounting:**
   - Use Secret Manager to store the Redis password.
   - Mount it as a file inside the Cloud Run container instead of an env var for higher security.
3. **VPC Service Controls:**
   - Create a Service Perimeter that includes your Project, preventing data exfiltration to external Buckets.
4. **Container Signing:**
   - Enable Binary Authorization.
   - Set up a policy that only allows images signed by your "Deployment CI" to run.
**Deliverable:** A project passing a "Security Command Center" scan with zero critical findings.

---

### Week 21-22: Advanced Observability
**Goal: Business-Driven Monitoring**
1. **Custom JVM Metrics:**
   - Use Micrometer to export Quarkus-specific metrics (Thread count, GC cycles) to Cloud Monitoring.
2. **Log-to-Metric Conversion:**
   - Create a log-based metric that counts "Successful Flight Purchases".
3. **SLO Dashboard:**
   - Create an SLI (Service Level Indicator) for "99% of searches complete in <200ms".
   - Set up an Error Budget alert that triggers when the 28-day reliability drops below 99.9%.
4. **Runbook Creation:**
   - Write a markdown runbook for "High Latency in fs-service" with specific SQL and Redis diagnostic steps.
**Deliverable:** A live dashboard showing Business KPIs (Purchases/min) side-by-side with System Health.

---

### Week 23-24: Immutable Infrastructure (Terraform)
**Goal: Everything-as-Code**
1. **Terraform Provisioning:**
   - Write HCL code to provision the entire stack: VPC, Cloud SQL, Redis, Pub/Sub, and Cloud Run.
2. **State Management:**
   - Store the Terraform state file in a GCS bucket with object versioning.
3. **CI/CD Integration:**
   - Update your `cloudbuild.yaml` to run `terraform plan` and `terraform apply --auto-approve` on every tag.
4. **Final Optimization Audit:**
   - Perform one last end-to-end benchmark.
   - Document the final p99 latency in an Architecture Decision Record (ADR).
**Deliverable:** A repository where a single command (`terraform apply`) rebuilds the entire optimized environment from scratch.

---

## 📊 Progress Tracker

| Phase | Weeks | Focus | Status |
|-------|-------|-------|--------|
| 1 | 1-6 | Cloud Run Mastery | ⬜ |
| 2 | 7-12 | Data Layer Optimization | ⬜ |
| 3 | 13-18 | End-to-End & Chaos | ⬜ |
| 4 | 19-24 | Production Hardening | ⬜ |

---

## 📈 Performance Targets

| Metric | Target | Stretch |
|--------|--------|---------|
| Cold start (P99) | <500ms | <200ms |
| Warm latency (P50) | <50ms | <20ms |
| Warm latency (P99) | <200ms | <100ms |
| Throughput | >1000 req/s | >5000 req/s |
| Availability | 99.9% | 99.95% |
| Error rate | <0.1% | <0.01% |

---

## 💰 Cost Estimate

This path requires more resources for extended testing:
- Cloud Run: ~$20-50/month (min-instances=1)
- Cloud SQL: ~$30-50/month (always-on for latency testing)
- Memorystore: ~$30-50/month (required for cache testing)
- Load testing: ~$10-20/month (Cloud Load Test)
- **Total: ~$100-170/month**

---

## 📝 Rules of Engagement

1. **Measure First:** Never optimize without baseline data.
2. **Root Cause Everything:** Don't settle for "it works." Understand *why*.
3. **Document Decisions:** Write Architecture Decision Records (ADRs) for all trade-offs.
4. **Reproduce Results:** All benchmarks must be reproducible.
5. **Quality Over Speed:** There's no deadline. Take the time to do it right.

---

## 🎓 When to Choose This Path

- You're building for production with real SLAs
- You're preparing for Staff/Principal engineer interviews
- You genuinely enjoy performance engineering
- You want portfolio-worthy work with measured results
- You have the luxury of unlimited learning time
