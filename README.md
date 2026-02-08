# 📚 GCP Learning Paths for FlightScanner

This repository contains three learning paths for deploying FlightScanner to Google Cloud Platform. Choose the path that matches your goals.

## Choose Your Path

| Path | Best For | Time Commitment | Goal |
|------|----------|-----------------|------|
| [Certification Path](./PATH_CERTIFICATION.md) | Passing the GCP Professional Cloud Developer exam | 8h/week (4h videos, 2h labs, 1h questions, 1h project) | Exam + Working Project |
| [Builder's Path](./PATH_BUILDERS.md) | Hands-on learning without certification | 8h/week (all project work) | Production-quality Deployment |
| [Performance Path](./PATH_PERFORMANCE.md) | Deep understanding, no time constraints | Unlimited | Optimized, Battle-tested System |

## FlightScanner Architecture Target

All paths aim for the same end-state:

```
┌─────────────────────────────────────────────────────────────┐
│                        Cloud Run                             │
│  ┌─────────────┐                    ┌──────────────┐        │
│  │ fs-service  │ ── Pub/Sub ─────── │ fs-warehouse │        │
│  │ (Cloud Run) │                    │ (Cloud Run)  │        │
│  └─────────────┘                    └──────────────┘        │
│         │                                  │                 │
│         │                                  │                 │
│    Memorystore                        Cloud SQL              │
│    (Redis)                           (PostgreSQL)            │
└─────────────────────────────────────────────────────────────┘
         │                                   │
         └───────── Cloud Trace + Logging ───┘
                           │
                    Cloud Build (CI/CD)
```

## Quick Comparison

| Aspect | Certification | Builder's | Performance |
|--------|--------------|-----------|-------------|
| Duration | 12 weeks | 12 weeks | 24+ weeks |
| Focus | Exam topics | Working system | Deep optimization |
| Failure tolerance | Low (bail out fast) | High (debug everything) | Very high (root cause everything) |
| Practice questions | Yes (20/week) | No | No |
| Video courses | Yes (4h/week) | No | Research papers/docs instead |
| Native Image | Optional | Optional | Required |
| Load testing | Basic | Moderate | Extensive |
| Cost | ~$50-100/month | ~$50-100/month | ~$100-200/month |
