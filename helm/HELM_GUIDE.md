# Helm Deployment & Rollback Guide

## Overview

Helm is a Kubernetes package manager that makes it easy to:
- Deploy applications with version control
- Perform automatic and manual rollbacks
- Manage environment-specific configurations
- Track deployment history

## Chart Structure

```
helm/visit-tracker/
├── Chart.yaml                    # Chart metadata (name, version, etc)
├── values.yaml                   # Default values
├── values/
│   ├── values-dev.yaml           # Development environment values
│   └── values-prod.yaml          # Production environment values
└── templates/
    ├── _helpers.tpl              # Template helper functions
    ├── namespace.yaml            # Namespace template
    ├── configmap.yaml            # ConfigMap template
    ├── deployment.yaml           # Deployment template
    ├── service.yaml              # Service template
    ├── hpa.yaml                  # Horizontal Pod Autoscaler
    └── pdb.yaml                  # Pod Disruption Budget
```

## Installation

### 1. Add Azure Storage Secret (prerequisite)
```bash
kubectl create secret generic azure-storage \
  --from-literal=connection-string='YOUR_CONNECTION_STRING' \
  -n visit-tracker
```

### 2. Install to Development
```bash
helm install visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-dev.yaml \
  --namespace visit-tracker \
  --create-namespace
```

### 3. Install to Production
```bash
helm install visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml \
  --namespace visit-tracker \
  --create-namespace
```

## Helm Release Management

### View Installation History
```bash
helm history visit-tracker -n visit-tracker
```

Output example:
```
REVISION  UPDATED                 STATUS    CHART               APP VERSION   DESCRIPTION
1         Wed Jul 29 10:00:00     deployed  visit-tracker-1.0.0 1.0.0         Install complete
2         Wed Jul 29 10:15:00     deployed  visit-tracker-1.0.0 1.0.0         Upgrade complete
3         Wed Jul 29 10:30:00     failed    visit-tracker-1.0.0 1.0.0         Upgrade "visit-tracker" failed
```

### List All Releases
```bash
helm list -n visit-tracker
```

### Get Current Release Values
```bash
helm get values visit-tracker -n visit-tracker
```

### Get Release Manifest
```bash
helm get manifest visit-tracker -n visit-tracker
```

## Automatic Rollback

### Rollback to Previous Revision
```bash
# Rollback 1 revision (last deployment)
helm rollback visit-tracker -n visit-tracker
```

### Rollback to Specific Revision
```bash
# Rollback to revision 1
helm rollback visit-tracker 1 -n visit-tracker
```

### Rollback with Cleanup Hooks
```bash
# Rollback and cleanup old resources
helm rollback visit-tracker 1 -n visit-tracker --cleanup-on-fail
```

### View Rollback in History
```bash
helm history visit-tracker -n visit-tracker
# After rollback, you'll see a new revision created
```

## Upgrade & Rollback Strategy

### Scenario 1: Update Image Version
```bash
# Upgrade with new image tag
helm upgrade visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml \
  --set image.tag=v1.2.0 \
  -n visit-tracker

# If it fails, automatic rollback
helm rollback visit-tracker -n visit-tracker
```

### Scenario 2: Blue-Green Deployment Strategy
```bash
# Deploy new version alongside current
helm install visit-tracker-v2 ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml \
  --set image.tag=v1.2.0 \
  --set service.name=visit-tracker-v2 \
  -n visit-tracker

# Switch traffic to v2 (update service selector)
kubectl patch service visit-tracker -n visit-tracker \
  -p '{"spec":{"selector":{"version":"v2"}}}'

# Delete old version if satisfied
helm uninstall visit-tracker -n visit-tracker
```

### Scenario 3: Canary Deployment
```bash
# Deploy canary with reduced replicas
helm upgrade visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml \
  --set deployment.replicaCount=1 \
  --set image.tag=v1.2.0-canary \
  -n visit-tracker --dry-run --debug

# If metrics are good, proceed with full upgrade
helm upgrade visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml \
  --set deployment.replicaCount=3 \
  --set image.tag=v1.2.0 \
  -n visit-tracker
```

## Monitoring During Deployment

### Watch Deployment Rollout
```bash
kubectl rollout status deployment/visit-tracker -n visit-tracker
```

### View Events During Deployment
```bash
kubectl get events -n visit-tracker --sort-by='.lastTimestamp'
```

### Monitor Pod Status
```bash
kubectl get pods -n visit-tracker -w
```

### Check Deployment Replicas
```bash
kubectl get deployment visit-tracker -n visit-tracker
```

## Revision Management

### Keep Only Last N Revisions
```bash
# Clean up old revisions (keep last 5)
# This is controlled by revisionHistoryLimit in Chart

# Current setting: 3 for dev, 10 for prod
# Edit values-prod.yaml to change:
# deployment:
#   revisionHistoryLimit: 10
```

### Delete Specific Revision (Not Recommended)
```bash
# Helm doesn't support deleting specific revisions
# To start fresh, uninstall and reinstall:
helm uninstall visit-tracker -n visit-tracker
helm install visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml \
  -n visit-tracker
```

## Integration with ArgoCD (GitOps)

### Update ArgoCD Application for Helm
Create `k8s/argocd/application-helm.yaml`:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: visit-tracker-helm
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/YOUR_USERNAME/sample-app
    targetRevision: main
    path: helm/visit-tracker
    helm:
      releaseName: visit-tracker
      values: |
        image:
          tag: latest
        deployment:
          replicaCount: 3
      valueFiles:
        - values/values-prod.yaml
  destination:
    server: https://kubernetes.default.svc
    namespace: visit-tracker
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
    # Auto-rollback on sync failure
    retry:
      limit: 5
      backoff:
        duration: 5s
        factor: 2
        maxDuration: 3m
```

Deploy with ArgoCD:
```bash
kubectl apply -f k8s/argocd/application-helm.yaml
```

## Troubleshooting

### Check Release Status
```bash
helm status visit-tracker -n visit-tracker
```

### Debug Template Rendering
```bash
helm template visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml
```

### Dry Run Before Upgrade
```bash
helm upgrade visit-tracker ./helm/visit-tracker \
  -f helm/visit-tracker/values/values-prod.yaml \
  --dry-run --debug \
  -n visit-tracker
```

### View Helm Hooks
```bash
helm get hooks visit-tracker -n visit-tracker
```

## Best Practices

1. **Always use -f values file** for consistency
2. **Test with --dry-run** before applying changes
3. **Keep revisionHistoryLimit high** for better rollback options
4. **Use semantic versioning** for chart versions
5. **Document environment-specific values** in values files
6. **Use PodDisruptionBudget** for high availability
7. **Enable HPA** for production workloads
8. **Test rollback procedures** regularly
9. **Monitor deployment metrics** during upgrades
10. **Keep Azure Storage secret** safe and separate

## Quick Reference

| Command | Purpose |
|---------|---------|
| `helm install` | Initial deployment |
| `helm upgrade` | Update deployment |
| `helm rollback` | Revert to previous version |
| `helm history` | View deployment history |
| `helm status` | Check current status |
| `helm uninstall` | Remove deployment |
| `helm get values` | View current values |
| `helm template` | Render templates |
| `helm diff` | Compare changes (requires plugin) |

## Next Steps

- [ ] Push Helm chart to Git
- [ ] Set up ArgoCD with Helm support
- [ ] Configure automatic rollback policies
- [ ] Test rollback procedure
- [ ] Monitor with Prometheus/Grafana
- [ ] Set up Helm chart registry (optional)
- [ ] Document deployment runbooks
