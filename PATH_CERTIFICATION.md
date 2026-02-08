# 🎓 Certification Path: Exam-First 12-Week Plan

## 🎯 Strategy

**Goal:** Pass the GCP Professional Cloud Developer exam while progressively moving FlightScanner to GCP.
**Constraint:** 8 hours/week max. Exam priority > Project priority.

### Time Split

| Activity | Hours/Week | Purpose |
|----------|------------|---------|
| Videos | 4h | Content coverage |
| Labs (Qwiklabs) | 2h | Guided hands-on |
| Practice Questions | 1h | Exam pattern recognition |
| FlightScanner Migration | 1h | Real-world application |

---

## 📅 The 12-Week Migration Journey

### Month 1: Foundation + Deploy fs-service (Weeks 1-4)

#### Week 1: Foundation & The "Hello World" Deploy
**Task: Infrastructure Setup & Compute Landing**
1. **Org & Hierarchy:**
   - Create a Folder named `FlightScanner-Dev` using `gcloud resource-manager folders create`.
   - Move your current project into this folder to ensure you inherit any future organization-level policies.
2. **Containerization without Dockerfiles:**
   - Add the `jib-maven-plugin` to your `fs-service` `pom.xml`.
   - Configure it to target `gcr.io/[PROJECT-ID]/fs-service:v1`.
3. **Artifact Registry:**
   - Enable the Artifact Registry API: `gcloud services enable artifactregistry.googleapis.com`.
   - Create a repository: `gcloud artifacts repositories create fs-repo --repository-format=docker`.
4. **Cloud Run Deployment:**
   - Run `mvn compile jib:build`.
   - Deploy: `gcloud run deploy fs-service --image gcr.io/[PROJECT-ID]/fs-service:v1 --region europe-west1 --allow-unauthenticated`.
**Deliverable:** A live HTTPS endpoint returning a JSON list of flights.

#### Week 2: Reliability & The "Graceful Exit"
**Task: Health Probes & Resource Management**
1. **MicroProfile Health:**
   - Add `quarkus-smallrye-health` extension to your project.
   - Create a `LivenessCheck` class that returns `UP` if the JVM is under healthy memory limits.
   - Create a `ReadinessCheck` class that returns `DOWN` until your internal flight caches are initialized.
2. **Graceful Shutdown:**
   - Implement a `@PreDestroy` method in your main service to log "SIGTERM received, draining Flyway migrations/connections".
3. **Cloud Run Tuning:**
   - Update your service to use these probes:
     ```bash
     gcloud run services update fs-service \
       --liveness-probe-path=/q/health/live \
       --readiness-probe-path=/q/health/ready \
       --cpu=1 --memory=512Mi
     ```
4. **Validation:**
   - Trigger a deployment and watch the "Log Stream" to see if the readiness probe waits for your app to finish starting before sending traffic.
**Deliverable:** Verified zero-downtime deployment where requests only hit "Live" instances.

#### Week 3: Traffic Management & Canary
**Task: Revision Management & Traffic Splitting**
1. **V2 Deployment:**
   - Change a minor string in your `fs-service` output (e.g., add "GCP-Hosted" to the flight name).
   - Build and deploy as a new revision but **tag it** without migrating traffic:
     ```bash
     gcloud run deploy fs-service --image [V2-IMAGE] --no-traffic --tag canary
     ```
2. **Direct Testing:**
   - Access the canary directly using the generated URL (e.g., `https://canary---fs-service-xxx.run.app`).
3. **Traffic Split:**
   - Split traffic 90/10: `gcloud run services update-traffic fs-service --to-tags canary=10`.
4. **Rollback:**
   - Practice a fast rollback if errors are "detected" (manual check for now) by moving 100% back to `LATEST`.
**Deliverable:** Demonstration of two versions running simultaneously with split traffic.

#### Week 4: Event-Driven Migration
**Task: Removing RabbitMQ for Pub/Sub**
1. **Topic Setup:**
   - Create a topic: `gcloud pubsub topics create flight-searches`.
2. **Publisher Implementation:**
   - Use the Google Cloud Java Client (`com.google.cloud:google-cloud-pubsub`).
   - Skeletonize a `PubSubService` that sends a JSON payload of the search request.
3. **Subscription Setup:**
   - Create a Push subscription:
     ```bash
     gcloud pubsub subscriptions create fs-warehouse-sub \
       --topic flight-searches \
       --push-endpoint=[WAREHOUSE-URL]/events
     ```
4. **Ingestion:**
   - Implement a REST endpoint in `fs-warehouse` to receive and log the incoming Pub/Sub POST request.
**Deliverable:** A flight search in `fs-service` now automatically triggers a log line in `fs-warehouse` via Cloud Pub/Sub.

---

### Month 2: Data Layer (Weeks 5-8)

#### Week 5: Managed Persistence (Cloud SQL)
**Task: Database Provisioning & Local Connectivity**
1. **Instance Creation:**
   - Create a PostgreSQL instance:
     ```bash
     gcloud sql instances create fs-db \
       --database-version=POSTGRES_14 \
       --tier=db-f1-micro \
       --region=europe-west1 \
       --root-password=[PASSWORD]
     ```
2. **Connectivity:**
   - Enable the Cloud SQL Admin API.
   - Download and run the `cloud-sql-proxy` locally:
     ```bash
     ./cloud-sql-proxy [INSTANCE-CONNECTION-NAME]
     ```
3. **Database Setup:**
   - Connect via `psql` (through the proxy) and create the `flights` database.
**Deliverable:** Successful `psql` connection to a GCP-managed database from your local machine.

#### Week 6: SQL Integration & Pooling
**Task: Quarkus to Cloud SQL Wiring**
1. **Dependency Update:**
   - Add `quarkus-jdbc-postgresql` and `quarkus-jdbc-cloudsql-postgres` (automatic proxy driver) to `fs-warehouse`.
2. **Configuration:**
   - Update `application.properties`:
     ```properties
     quarkus.datasource.db-kind=postgresql
     quarkus.datasource.jdbc.url=jdbc:postgresql:///flights?cloudSqlInstance=[INSTANCE-CONNECTION-NAME]&socketFactory=com.google.cloud.sql.postgres.SocketFactory&user=[USER]&password=[PASSWORD]
     quarkus.datasource.jdbc.max-size=10
     ```
3. **Deployment:**
   - Deploy `fs-warehouse` as a Cloud Run service.
4. **Validation:**
   - Trigger a flight search that pushes to Pub/Sub → triggers `fs-warehouse` → persists to SQL.
**Deliverable:** A flight search record successfully appearing in the `records` table in Cloud SQL.

#### Week 7: Caching & VPC Access
**Task: Memorystore Redis Integration**
1. **Redis Provisioning:**
   - Create a Redis instance: `gcloud redis instances create fs-cache --size=1 --region=europe-west1`.
2. **VPC Connector:**
   - Cloud Run needs a connector to talk to Redis (Private IP):
     ```bash
     gcloud compute networks vpc-access connectors create fs-connector \
       --network default --region europe-west1 --range 10.8.0.0/28
     ```
3. **Code Update:**
   - Use Quarkus Redis client to cache airline search results for 5 minutes.
4. **Deploy:**
   - `gcloud run services update fs-service --vpc-connector fs-connector`.
**Deliverable:** Search latency drops from ~200ms to <20ms on repeat requests.

#### Week 8: Object Storage & Security
**Task: GCS & Signed URLs**
1. **Bucket Creation:**
   - `gcloud storage buckets create gs://fs-attachments-[ID]`.
2. **Signed URL Logic:**
   - Implement an endpoint in `fs-service` that uses the GCS SDK to generate a "Signed URL" (V4) for `PUT` operations.
3. **IAM Binding:**
   - Ensure the Cloud Run service account has `roles/storage.objectCreator` on the bucket.
4. **Testing:**
   - Get the URL via API and use `curl -X PUT -H "Content-Type: image/jpeg" --data-binary @test.jpg "[SIGNED-URL]"` to upload.
**Deliverable:** Successful file upload to GCS without making the bucket public.

---

### Month 3: Production Readiness (Weeks 9-12)

#### Week 9: Production Identity (No Keys!)
**Task: Workload Identity & Least Privilege**
1. **Service Accounts:**
   - Create `fs-runner@...` service account.
   - Bind it to Cloud Run: `gcloud run services update fs-service --service-account fs-runner@...`.
2. **Secret Manager:**
   - Store the Redis password in Secret Manager.
   - Grant `roles/secretmanager.secretAccessor` to `fs-runner`.
3. **Key Cleanup:**
   - Delete all JSON key files from your project.
   - Update code to use `GoogleCredentials.getApplicationDefault()`.
**Deliverable:** Application boots and connects to all services (SQL, Redis, GCS) with ZERO local key files.

#### Week 10: Observability (Tracing)
**Task: Distributed Tracing with OpenTelemetry**
1. **Instrumentation:**
   - Add OpenTelemetry SDK to `fs-service`.
   - Propagate the `traceparent` header in your HTTP calls and Pub/Sub attributes.
2. **Cloud Trace:**
   - Enable the Cloud Trace API.
3. **Custom Spans:**
   - Wrap your Redis call in a custom span to see exactly how long the cache lookup takes vs. the DB.
**Deliverable:** A single trace in the GCP console that shows the user request → Service → Pub/Sub → Warehouse → SQL.

#### Week 11: CI/CD Pipeline
**Task: Fully Automated Cloud Build**
1. **cloudbuild.yaml:**
   - Step 1: `mvn test`
   - Step 2: `mvn compile jib:build`
   - Step 3: `gcloud run deploy ... --tag production`
2. **Triggers:**
   - Connect your GitHub repo to GCP.
   - Set up a trigger to run on `main` branch push.
3. **Scan:**
   - Enable Container Analysis to see any critical vulnerabilities in your Jib-built image.
**Deliverable:** A push to GitHub results in a fresh Cloud Run deployment in under 5 minutes.

#### Week 12: Final Review & Exam Prep
**Course:** Review weak areas + Practice Exams
**Focus:**
- Re-watch complex topics (Networking, IAM)
- Complete official sample questions
- Take full practice exams

**Task:** Final Review
1. Final end-to-end test.
2. Ensure all 12-Factor principles are met.
**Deliverable:** Validated, running architecture.

---

## 📊 Progress Tracker

- [ ] Week 1: Cloud Run
- [ ] Week 2: Reliability
- [ ] Week 3: Traffic Splitting
- [ ] Week 4: Pub/Sub
- [ ] Week 5: Cloud SQL Setup
- [ ] Week 6: SQL Integration
- [ ] Week 7: Redis Cache
- [ ] Week 8: Signed URLs
- [ ] Week 9: Workload Identity
- [ ] Week 10: Tracing
- [ ] Week 11: CI/CD
- [ ] Week 12: Done

---

## 📝 Rules of Engagement

1. **Practice First:** Practice questions (20/week) are mandatory.
2. **Time Box:** Deep dives are limited to 1 hour. If stuck, stop and move to theory.
3. **Exam Focus:** This project is a learning tool, not a production deliverable. Prioritize exam topics over code perfection.

---

## 📚 Study Resources

### Official
- [Official Sample Questions](https://docs.google.com/forms/d/e/1FAIpQLSfFeB8zBNi2q-ar0V7iIguhk2e6P-UkrJ8OJfg6n0k6HcYLDQ/viewform)
- [Exam Guide PDF](https://services.google.com/fh/files/misc/professional_cloud_developer_exam_guide_english.pdf)
- [Cloud Skills Boost Path](https://www.cloudskillsboost.google/paths/19)

### Community
- [Matt Lui's Study Notes](https://mattlui.com/posts/pcd-notes/) - Covers all 91 exam topics

### Practice Questions
- [Whizlabs](https://www.whizlabs.com/google-cloud-certified-professional-cloud-developer/) (~$20)
- [Udemy (in28minutes)](https://www.udemy.com/course/google-cloud-certified-professional-cloud-developer/) (~$15)
