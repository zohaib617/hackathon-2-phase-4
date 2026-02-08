# Kubernetes Quickstart Guide

## Overview
This guide provides instructions for deploying the Todo Chatbot application to Kubernetes using Helm charts.

## Prerequisites
- Kubernetes cluster (Minikube recommended for local development)
- Helm 3.x installed
- kubectl configured to connect to your cluster

## Step-by-Step Deployment

### 1. Start Minikube (for local development)
```bash
minikube start
minikube addons enable dashboard
minikube addons enable ingress
eval $(minikube docker-env)
```

### 2. Verify Cluster Status
```bash
kubectl cluster-info
kubectl get nodes
```

### 3. Deploy Using Helm
```bash
# Navigate to the helm directory
cd helm

# Install the chart
helm install todo-app todo-chatbot-stack/

# Verify installation
helm list
```

### 4. Check Pod Status
```bash
kubectl get pods
kubectl get services
```

### 5. Access the Application
```bash
# Get the frontend service URL
minikube service todo-frontend-svc

# Or use port forwarding for development
kubectl port-forward svc/todo-frontend-svc 3000:3000
```

## Configuration Options
You can customize the deployment by creating a custom values file:

```bash
# Create a custom values file
cp todo-chatbot-stack/values.yaml my-values.yaml

# Edit my-values.yaml with your custom configuration
# Then install with custom values:
helm install todo-app todo-chatbot-stack/ -f my-values.yaml
```

## Scaling the Application
```bash
# Scale frontend replicas
kubectl scale deployment todo-frontend-deployment --replicas=3

# Scale backend replicas
kubectl scale deployment todo-backend-deployment --replicas=3
```

## Monitoring
```bash
# Check logs for frontend
kubectl logs -l app=todo-frontend

# Check logs for backend
kubectl logs -l app=todo-backend

# Check logs for database
kubectl logs -l app=todo-database
```

## Cleanup
```bash
# Uninstall the release
helm uninstall todo-app

# Verify deletion
helm list
```

## Troubleshooting
- If pods are stuck in "Pending" state, check available resources
- If services aren't accessible, verify NodePort allocation
- For database connection issues, check secrets and ConfigMaps
- Use `kubectl describe pod <pod-name>` for detailed status information