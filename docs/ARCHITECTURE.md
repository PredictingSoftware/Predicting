# Architecture

```mermaid
flowchart LR
A[RSS/HTML Sources] --> B[Ingestion Pipeline]
B --> C[(PostgreSQL)]
B --> D[Classifier]
D --> C
C --> E[Risk Scoring]
E --> C
E --> F[Alerts Engine]
F --> G[In-app/email]
C --> H[FastAPI]
H --> I[React Dashboard]
J[Scheduler] --> K[RQ Queue]
K --> L[Worker]
L --> B
```
