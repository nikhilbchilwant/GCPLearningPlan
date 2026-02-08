# 🔧 Builder's Path: Pure Hands-On GCP Learning

## Philosophy

> "I don't care about the exam. I want FlightScanner running on GCP, battle-tested, and I want to *understand* what I built."

### Key Differences from Certification Path

| Aspect | Certification Path | Builder's Path |
|--------|-------------------|----------------|
| **Time Split** | 4h videos, 2h labs, 1h questions, 1h project | **8h ALL project work** |
| **Depth** | Broad (cover all exam topics) | **Deep (master fewer topics)** |
| **Tolerance for Failure** | Low (time-boxed, bail out fast) | **High (debug, learn from mistakes)** |
| **Goal** | Pass the exam | **Production-quality deployment** |
| **Learning Style** | Video-first, theoretical | **Video-guided practical application** |

---

## 🎯 The 12-Week Journey

**Time Budget:** 8 hours/week (all hands-on)
**Goal:** FlightScanner running on GCP with real traffic capability

---

### Week 1-2: Get Something Running (The "Hello World" Sprint)

**Core Concept:** Infrastructure, Identity, and Compute
**Relevant Course Material:** *Google Cloud Fundamentals: Core Infrastructure*

**Watch List (As Needed):**
- *M2: Resources & Access in the Cloud* (Hierarchy & IAM)
- *M3: Virtual Machines & Networks in the Cloud* (VPC/GCE)
- *M5: Containers in the Cloud* (Pods/Deployments/Services)
- *M6: Applications in the Cloud* (Cloud Run/App Engine)

**Tasks (16h total):**
1. **Infrastructure Setup:**
   - Create an Organization Node (or use default)
   - Create a Folder hierarchy: `Production/` and `Development/`
   - Create your Project inside `Development/`
2. **Identity Experiment (IAM Inheritance):**
   - Give a collaborator (or second test account) "Viewer" role at the Folder level.
   - Try to "Deny" access at the Project level. *Learning: Explicit Deny rules take precedence.*
3. **Compute Setup:**
   - Build container with Jib (`mvn compile jib:build`)
   - Push to Artifact Registry
   - Deploy to Cloud Run (allow unauthenticated)
4. **Experiment:** What happens when you deploy a broken image? How does Cloud Run handle it (Revision health)?

**Deliverable:** Live URL returning flight data + Documented IAM inheritance behavior

---

### Week 3-4: Make It Reliable (The "It Crashed at 3 AM" Sprint)

**Core Concept:** Resilience & Observability
**Tasks (16h total):**
1. **Health Instrumentation:**
   - Add `quarkus-smallrye-health`.
   - Implement a "Database Health" check that pings a dummy table.
   - Implement a "Pub/Sub Readiness" check.
2. **Graceful Draining:**
   - Use `@Observes ShutdownEvent` to log "Stopping event consumers".
   - Set `quarkus.shutdown.timeout=30s` in properties.
3. **Chaos Experiment (Cold Start):**
   - Set Cloud Run `--min-instances 0` and `--max-instances 1`.
   - Measure the time from "Request sent" to "Log initialized".
   - Practice "Native Image" build with Mandrel/GraalVM to compare.
4. **Monitoring Mastery:**
   - Create a dashboard in Cloud Monitoring with:
     - Request Count (by status code)
     - Average Latency
     - CPU/Memory usage of Cloud Run service.
5. **Alerting:** Configure an Email notification if the 5xx error rate exceeds 1% over a 5-minute window.
**Deliverable:** A dashboard showing real-time health + verified graceful shutdown logs.

---

### Week 5-6: Add Real Persistence (The "My Data Disappeared" Sprint)

**Core Concept:** Managed Databases & Connection Optimization
**Tasks (16h total):**
1. **Cloud SQL Auto-Scaling:**
   - Provision a Cloud SQL instance with "Storage Auto-resize" enabled.
2. **Connection Pooling Strategy:**
   - Configure HikariCP with a max pool size of 20.
   - **Experiment:** Stress your app with `hey -n 1000 -c 50` while the pool is small (e.g., 2). Observe the "Connection acquisition timeout" errors in logs.
3. **Migration Management:**
   - Use Flyway or Liquibase via Quarkus to manage your schema.
   - **Experiment:** Deploy a new revision with a "broken" migration. See how Quarkus/Cloud Run handles the failed startup.
4. **Query Performance:**
   - Enable "Query Insights" on the Cloud SQL console.
   - Identify your most expensive search query and add the necessary indexing.
**Deliverable:** A database schema managed by code + Query Insights report showing <10ms index hits.

---

### Week 7-8: Connect the Services (The "Microservices Hell" Sprint)

**Core Concept:** Pub/Sub & Retry Strategies
**Tasks (16h total):**
1. **Pub/Sub Publisher:** Implement a retry policy using Exponential Backoff for when the Pub/Sub API is "unavailable" (mocked via local wrapper).
2. **Subscriber Resilience:**
   - Create a Dead Letter Topic (DLT): `gcloud pubsub topics create flight-searches-dead`.
   - Update your subscription to use this DLT after 5 failed delivery attempts.
3. **Poison Message Test:**
   - Send a malformed JSON message directly to the topic.
   - Watch it rotate through retries in your `fs-warehouse` logs.
   - Verify it eventually lands in the Dead Letter Topic.
4. **Correlation IDs:**
   - Add a `correlation-id` to every search request.
   - Log this ID in both `fs-service` and `fs-warehouse`.
**Deliverable:** A fully asynchronous pipeline that can survive code-level failures without losing data.

---

### Week 9-10: Add Speed (The "Why Is It So Slow" Sprint)

**Core Concept:** Distributed Caching & Networking
**Tasks (16h total):**
1. **Redis Networking:**
   - Create a Memorystore instance.
   - Set up the VPC Access Connector.
2. **Advanced Caching:**
   - Implement a "Read-Through" pattern:
     ```java
     public Flight getFlight(id) {
         Flight cached = redis.get(id);
         if (cached == null) {
             Flight db = sql.find(id);
             redis.set(id, db, duration);
             return db;
         }
         return cached;
     }
     ```
3. **Cache Invalidation:** Implement a listener that deletes the Redis key whenever a flight price is updated in the database.
4. **Performance Benchmarking:**
   - Run `ab -n 5000 -c 20` against your service.
   - Compare the results with and without Redis enabled.
**Deliverable:** Benchmark report showing 95th percentile latency improvement.

---

### Week 11-12: Production Hardening (The "Ready for Real Users" Sprint)

**Core Concept:** Security, Identity, and Tracing
**Tasks (16h total):**
1. **IAM Security Audit:**
   - Remove the default Compute Engine service account from your project.
   - Create a "Least Privilege" account for Cloud Run with only:
     - `roles/pubsub.publisher`
     - `roles/redis.viewer`
     - `roles/cloudsql.client`
2. **Secret Manager Integration:**
   - Move your database credentials and API keys into Secret Manager.
   - Mount these as Environment Variables inside Cloud Run:
     ```bash
     gcloud run services update fs-service \
       --set-secrets=DB_PASS=db-pass-secret:latest
     ```
3. **Observability (The Final Pane):**
   - Add OpenTelemetry tracing.
   - View your entire "Service Mesh" diagram in Cloud Trace.
   - Ensure your logs includes the `trace_id` for easy filtering.
**Deliverable:** A locked-down, fully traceable, and automated environment.

---

## 📊 Progress Tracker

| Week | Focus | Hours | Status |
|------|-------|-------|--------|
| 1-2 | Deploy fs-service | 16h | ⬜ |
| 3-4 | Reliability + Chaos | 16h | ⬜ |
| 5-6 | Cloud SQL integration | 16h | ⬜ |
| 7-8 | Pub/Sub + async flow | 16h | ⬜ |
| 9-10 | Caching + performance | 16h | ⬜ |
| 11-12 | CI/CD + hardening | 16h | ⬜ |

**Total:** 96 hours of pure hands-on work

---

## 🔥 The "Experiment" Mindset

Unlike the certification path, you have **permission to break things**.

After each major feature, ask yourself:
1. **What happens if this fails?** (Then make it fail)
2. **What happens under load?** (Then load test it)
3. **What happens with bad input?** (Then send bad input)
This is how you build intuition that no video course can teach.

---

## 💰 Cost Management

**Warning:** GCP costs money. Budget ~$50-100/month for this path.

**Cost-Saving Tips:**
1. Use `e2-micro` for Cloud SQL (smallest)
2. Delete resources after each session (`gcloud run services delete`)
3. Set up billing alerts at $25, $50, $100
4. Use Cloud Run's scale-to-zero (you pay only when requests are served)
5. Delete Memorystore when not actively testing (it runs 24/7)

---

## 📝 Rules of Engagement

1. **No Shortcuts:** If something breaks, debug it. That's where the learning is.
2. **Document Failures:** Keep a `LEARNINGS.md` file. Write down every "aha" moment.
3. **Production Mindset:** Pretend real users are depending on this. How would you handle an outage?
4. **Celebrate Small Wins:** Each working integration is an achievement. Take a screenshot for your portfolio.
