# Docker Deployment Guide

This guide explains how to build and run the FastAPI application using Docker for AWS ECS deployment.

## Building the Docker Image

Build the Docker image:

```bash
docker build -t engie-powerplant-api:latest .
```

## Running Locally

Run the container locally:

```bash
docker run -p 8000:8000 engie-powerplant-api:latest
```

The API will be available at:
- Swagger UI: http://localhost:8000/docs
- API Base: http://localhost:8000

## Environment Variables

The following environment variables can be configured:

- `DEBUG`: Enable debug mode (default: `False`)
- `APP_VERSION`: Application version (default: `1.0.0`)

Example with custom environment variables:

```bash
docker run -p 8000:8000 \
  -e DEBUG=False \
  -e APP_VERSION=1.0.0 \
  engie-powerplant-api:latest
```

## AWS ECS Deployment

### Prerequisites

1. AWS CLI configured
2. Docker image pushed to ECR (Elastic Container Registry)

### Build and Push to ECR

```bash
# Get ECR login token
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com

# Build the image
docker build -t engie-powerplant-api:latest .

# Tag the image
docker tag engie-powerplant-api:latest <account-id>.dkr.ecr.<region>.amazonaws.com/engie-powerplant-api:latest

# Push to ECR
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/engie-powerplant-api:latest
```

### ECS Task Definition

The container exposes port 8000 and includes a health check. Configure your ECS task definition with:

- **Container Port**: 8000
- **Host Port**: 8000 (or map to your ALB/NLB)
- **Health Check**: Uses the built-in HEALTHCHECK command

### API Gateway Integration

When deploying behind an API Gateway:

1. Configure the API Gateway to forward requests to your ECS service
2. Ensure the ECS service is accessible from the API Gateway (VPC configuration)
3. The application listens on `0.0.0.0:8000` to accept connections from the gateway

## Image Details

- **Base Image**: `python:3.11-slim` (lightweight Linux image)
- **Size**: ~150-200MB (optimized)
- **User**: Runs as non-root user (`appuser`) for security
- **Port**: 8000
- **Health Check**: Built-in HTTP health check on `/docs` endpoint

## Security Notes

- Container runs as non-root user
- Debug mode disabled by default in production
- Minimal base image reduces attack surface
