# Analytics Dashboard - Kubernetes & GitOps Project

A simple Python FastAPI web application that provides analytics data by country and stores information in Azure Table Storage.

## Quick Start

### Prerequisites
- Python 3.11+
- Docker
- Kubernetes cluster (for deployment)
- Azure Storage Account
- GitHub account with GHCR access

### Local Development

1. **Clone and setup**
   ```bash
   cd sample-app
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure Azure Storage** (optional for local testing)
   ```bash
   export AZURE_STORAGE_CONNECTION_STRING="your-connection-string"
   export AZURE_TABLE_NAME="visits"
   ```

3. **Run the application**
   ```bash
   python app.py
   ```
   
   Visit `http://localhost:8000` - Dashboard with stats
   Visit `http://localhost:8000/docs` - API documentation (Swagger)
   Visit `http://localhost:8000/redoc` - API documentation (ReDoc)

## Docker

Build and run locally:
```bash
docker build -t analytics-dashboard:latest .
docker run -e AZURE_STORAGE_CONNECTION_STRING="your-connection-string" \
           -p 8000:8000 analytics-dashboard:latest
```

Then visit `http://localhost:8000` to access the dashboard.

## Project Structure

```
sample-app/
├── app.py                    # FastAPI application entry point
├── config.py                 # Configuration & Azure Storage initialization
├── services.py               # Business logic functions
├── routes.py                 # API endpoint definitions
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container build config
├── .env.example              # Environment template
├── static/                   # Frontend files (served by FastAPI)
│   ├── index.html            # Dashboard page
│   ├── style.css             # Dashboard styling
│   └── script.js             # Dashboard JavaScript
├── .github/
│   └── workflows/
│       └── ci-cd.yaml        # GitHub Actions pipeline
└── k8s/
    ├── namespace.yaml
    ├── configmap.yaml
    ├── deployment.yaml
    ├── service.yaml
    └── argocd/
└── helm/
    ├── HELM_GUIDE.md
    └── visit-tracker/
```

## Frontend

The application includes a modern dashboard frontend that:
- Displays service health status
- Shows analytics statistics (total events, unique countries, last event time)
- Lists top countries by event count
- Auto-refreshes metrics every 5-10 seconds
- Makes API calls to backend endpoints

**Files:**
- `static/index.html` - Dashboard page
- `static/style.css` - Responsive styling
- `static/script.js` - Dashboard JavaScript (fetches data from API)

## Kubernetes Deployment (Raw Manifests)

### 1. Create Azure Storage Secret
```bash
kubectl create secret generic azure-storage \
  --from-literal=connection-string='YOUR_CONNECTION_STRING' \
  -n analytics-dashboard
```

### 2. Update the deployment image
Edit the Helm values and replace `YOUR_USERNAME` with your GitHub username:
```yaml
image:
  repository: ghcr.io/YOUR_USERNAME/analytics-dashboard
  tag: latest
```

### 3. Deploy with Helm
```bash
helm install analytics-dashboard ./helm \
  -f helm/values/values-dev.yaml \
  --namespace analytics-dashboard \
  --create-namespace
```

### 4. Verify
```bash
kubectl get pods -n analytics-dashboard
kubectl port-forward -n analytics-dashboard svc/analytics-dashboard 8000:80
```

## Helm Deployment (Recommended for Rollback)

Helm provides automatic versioning and rollback capabilities. See [helm/HELM_GUIDE.md](helm/HELM_GUIDE.md) for detailed instructions.

### Quick Start with Helm

1. **Create Azure Storage Secret**
```bash
kubectl create secret generic azure-storage \
  --from-literal=connection-string='YOUR_CONNECTION_STRING' \
  -n analytics-dashboard
```

2. **Install with Development values**
```bash
helm install analytics-dashboard ./helm \
  -f helm/values/values-dev.yaml \
  --namespace analytics-dashboard \
  --create-namespace
```

3. **Or install with Production values**
```bash
helm install analytics-dashboard ./helm \
  -f helm/values/values-prod.yaml \
  --namespace analytics-dashboard \
  --create-namespace
```

4. **View Deployment History**
```bash
helm history analytics-dashboard -n analytics-dashboard
```

5. **Rollback to Previous Version**
```bash
helm rollback analytics-dashboard -n analytics-dashboard
```

See [helm/HELM_GUIDE.md](helm/HELM_GUIDE.md) for complete Helm commands and deployment strategies.

## GitOps with ArgoCD

### 1. Install ArgoCD
```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

### 2A. Deploy with ArgoCD (Raw Manifests)
Update and apply `k8s/argocd/application.yaml`:
```bash
kubectl apply -f k8s/argocd/application.yaml
```

### 2B. Deploy with ArgoCD (Helm) - Recommended for Automatic Rollback
Update and apply `k8s/argocd/application-helm.yaml`:
```bash
kubectl apply -f k8s/argocd/application-helm.yaml
```

Helm integration provides automatic rollback capabilities with ArgoCD's sync retry strategy.

### 3. Access ArgoCD UI
```bash
kubectl port-forward -n argocd svc/argocd-server 8443:443
# Login with admin / $(kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d)
```

## GitHub Actions CI/CD

The workflow automatically builds and pushes Docker images to GHCR when you push to `main` or `develop` branches.

Make sure your GitHub repository has public visibility for GHCR or configure appropriate secrets.

## API Endpoints

- `GET /` - **Dashboard + Analytics Recording** (records analytics data by country, serves HTML)
- `GET /static/*` - Static files (CSS, JS, images)
- `GET /api/health` - Service health check (returns 200 OK)
- `GET /api/stats` - Analytics statistics (placeholder)
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation (ReDoc)

## Environment Variables

- `AZURE_STORAGE_CONNECTION_STRING` - Azure Storage connection string
- `AZURE_TABLE_NAME` - Table name in Azure Table Storage (default: "visits")

## Database Schema (Azure Table Storage)

**Table: `analytics`**

Each event is stored as an entity with the following properties:

| Property | Type | Description |
|----------|------|-------------|
| PartitionKey | String | Country name (enables efficient querying by country) |
| RowKey | String | Unique identifier (timestamp + UUID for uniqueness) |
| country | String | Country name |
| ip | String | IP address |
| timestamp | String | ISO format timestamp of the event |

**Example Entity:**
```json
{
  "PartitionKey": "United States",
  "RowKey": "2026-07-29T10:30:45.123456#a1b2c3d4",
  "country": "United States",
  "ip": "203.0.113.45",
  "timestamp": "2026-07-29T10:30:45.123456"
}
```

This schema allows for:
- ✅ Efficient queries by country (PartitionKey)
- ✅ Time-based sorting within countries (RowKey)
- ✅ Auto-partitioning by Table Storage
- ✅ Scalability for high volume data

## Architecture

```
┌─────────────────────┐
│   Client Request    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   FastAPI Server    │
│  (Health + Record)  │
└──────────┬──────────┘
           │
    ┌──────┴──────────────┐
    ▼                     ▼
┌────────────┐  ┌──────────────────────┐
│   IP-API   │  │ Azure Table Storage  │
│  (Geoloc)  │  │ (Analytics Records)  │
└────────────┘  └──────────────────────┘
```

## Next Steps

- [ ] Set up Azure Storage Account
- [ ] Configure GitHub repository secrets
- [ ] Update deployment image references
- [ ] Deploy to Kubernetes cluster
- [ ] Set up ArgoCD for GitOps
- [ ] Monitor with Azure Monitor/Prometheus
- [ ] Add authentication to API
- [ ] Implement stats aggregation endpoint

## License

MIT
