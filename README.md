# Automated Multi-Environment CI/CD Pipeline

![CI/CD](https://github.com/vindyacharuni/automated-multi-environment-cicd/actions/workflows/deploy.yml/badge.svg)

A containerized Node.js application with automated testing, Docker image building, publishing, and an automated smoke test, all running through GitHub Actions and GitHub Container Registry (GHCR). The project supports separate development and production environments using Docker Compose, and the application can also be deployed to a Kubernetes cluster.

**Repository:** https://github.com/vindyacharuni/automated-multi-environment-cicd

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Technologies Used](#technologies-used)
- [Project Features](#project-features)
- [Project Structure](#project-structure)
- [Application Endpoints](#application-endpoints)
- [Getting Started](#getting-started)
- [Running Automated Tests](#running-automated-tests)
- [Running the Production Environment](#running-the-production-environment)
- [Running the Development Environment](#running-the-development-environment)
- [Managing Docker Containers](#managing-docker-containers)
- [CI/CD Pipeline](#cicd-pipeline)
- [Smoke Test](#smoke-test)
- [Kubernetes Deployment](#kubernetes-deployment)
- [Pulling the Latest Docker Image](#pulling-the-latest-docker-image)
- [Learning Outcomes](#learning-outcomes)
- [Future Improvements](#future-improvements)
- [Author](#author)

## Overview

This project demonstrates how a software application can move through a CI/CD workflow using modern DevOps tools.

Whenever code is pushed to the configured GitHub branches, GitHub Actions automatically runs the application tests. When the tests pass on a push event, the workflow builds a Docker image and publishes it to GitHub Container Registry. A final smoke-test job then starts the published image and uses a Python script to verify that the application is healthy.

Docker Compose is used to configure and run separate development and production environments. Kubernetes manifests are also provided to run the application with multiple replicas, health probes, scaling, and rollback.

## Architecture

```text
              Developer
                  |
                  v
             GitHub Repo
                  |
                  v
             GitHub Actions
                  |
             Run Jest Tests
                  |
             Tests Passed?
                  |
                  v
          Build Docker Image
                  |
                  v
         GitHub Container Registry
                  |
                  v
        Smoke Test (Python script
        checks /health on the image)
                  |
        +---------+-------------------+
        |                             |
        v                             v
   Ubuntu VM                   Kubernetes (kind)
   Docker Compose              3 replicas + probes
    /         \
   v           v
Production   Development
Port 3000     Port 3001
```

*Note: The workflow automates testing, image building, publishing, and smoke testing. Deployment to the Ubuntu VM and to the Kubernetes cluster is currently performed manually.*

## Technologies Used

| Technology | Purpose |
|---|---|
| Node.js | Application runtime |
| Express.js | Backend framework |
| JavaScript | Application development |
| Jest | Automated testing |
| Supertest | HTTP endpoint testing |
| Python | Smoke-test and health-check scripting |
| Docker | Application containerization |
| Docker Compose | Multi-environment configuration |
| Kubernetes (kind) | Container orchestration on a local cluster |
| kubectl | Managing the Kubernetes cluster |
| GitHub Actions | CI/CD automation |
| GitHub Container Registry | Docker image storage |
| Ubuntu Linux | Deployment and testing environment |
| Git and GitHub | Version control and source code management |
| VirtualBox | Local virtual machine environment |

## Project Features

- REST API developed using Node.js and Express.js.
- Application health-check endpoint.
- Dockerized application using a production-oriented Dockerfile.
- Dedicated Dockerfile for running automated tests.
- Automated Jest tests.
- GitHub Actions workflow with test, build, and smoke-test jobs.
- Automated Docker image building and publishing.
- Docker image versioning using Git commit SHA and `latest` tags.
- Python smoke test that verifies each published image before the pipeline passes.
- Separate development and production configurations.
- Environment-specific port mapping.
- Container restart policy.
- Kubernetes Deployment and Service with 3 replicas, readiness probe, and liveness probe.
- Tested scaling, self-healing, rolling restart, and rollback on Kubernetes.

## Project Structure

```text
automated-multi-environment-cicd/
│
├── .github/
│   └── workflows/
│       └── deploy.yml
│
├── k8s/
│   └── app.yaml
│
├── scripts/
│   └── healthcheck.py
│
├── src/
│   ├── app.js
│   └── server.js
│
├── tests/
│   └── app.test.js
│
├── Dockerfile
├── Dockerfile.test
├── docker-compose.yml
├── docker-compose.dev.yml
├── package.json
├── package-lock.json
└── README.md
```

## Application Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the application welcome message and environment information |
| GET | `/health` | Returns the application health status |

The application uses environment variables to configure its runtime environment and port.

## Getting Started

### Prerequisites

Install the following tools:

- Git
- Docker Engine
- Docker Compose plugin
- Python 3 (only needed to run the health-check script locally)
- kubectl and kind (only needed for the Kubernetes deployment)

Node.js is not required on the Ubuntu host when using the provided Docker-based test and application workflows.

### 1. Clone the repository

```bash
git clone https://github.com/vindyacharuni/automated-multi-environment-cicd.git
```

### 2. Navigate to the project directory

```bash
cd automated-multi-environment-cicd
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
NODE_ENV=production
PORT=3000
```

Do not commit your `.env` file to GitHub.

## Running Automated Tests

The project includes a dedicated Dockerfile for executing tests inside a container.

Build the test image:

```bash
docker build -f Dockerfile.test -t cicd-test .
```

Run the tests:

```bash
docker run --rm cicd-test
```

The test suite checks the application endpoints, including the welcome endpoint and health-check endpoint.

## Running the Production Environment

Start the production application:

```bash
docker compose -p automated-cicd-prod -f docker-compose.yml up -d
```

Check running containers:

```bash
docker ps
```

Access the application:

```text
http://localhost:3000
```

## Running the Development Environment

The development configuration overrides the production port mapping.

Start the development environment:

```bash
docker compose -p automated-cicd-dev -f docker-compose.yml -f docker-compose.dev.yml up -d
```

Access the development application:

```text
http://localhost:3001
```

Both environments can run simultaneously using different host ports.

## Managing Docker Containers

View running containers:

```bash
docker ps
```

View all containers:

```bash
docker ps -a
```

View Docker images:

```bash
docker images
```

View application logs:

```bash
docker logs cicd-compose-app
```

Stop the production environment:

```bash
docker compose -p automated-cicd-prod -f docker-compose.yml down
```

Stop the development environment:

```bash
docker compose -p automated-cicd-dev -f docker-compose.yml -f docker-compose.dev.yml down
```

## CI/CD Pipeline

The project uses GitHub Actions to automate testing, building, publishing, and verification.

### Workflow Triggers

The workflow runs when:

- Code is pushed to the `main` branch.
- Code is pushed to the `develop` branch.
- A pull request targets the `main` branch.

### Job 1: Run Tests

The testing job:

1. Checks out the source code.
2. Sets up Node.js 22.
3. Installs dependencies using `npm ci`.
4. Runs automated tests using `npm test`.

### Job 2: Build and Push Docker Image

After the test job succeeds, the build job runs for push events.

It:

1. Checks out the source code.
2. Configures Docker Buildx.
3. Authenticates with GitHub Container Registry.
4. Builds the Docker image.
5. Pushes the image to GHCR.

The image is published using two tags:

```text
ghcr.io/vindyacharuni/automated-multi-environment-cicd:latest

ghcr.io/vindyacharuni/automated-multi-environment-cicd:<commit-sha>
```

The workflow uses GitHub's `GITHUB_TOKEN` for registry authentication. The commit SHA tag makes every build traceable to an exact commit and allows a specific version to be redeployed, while `latest` always points to the newest build.

### Job 3: Smoke Test

After the image is published, the smoke-test job verifies that it actually works. See the [Smoke Test](#smoke-test) section below.

## Smoke Test

The smoke-test job runs after the image has been pushed to GHCR. It does not rebuild anything. It tests the exact image that was just published.

It:

1. Checks out the source code and sets up Python 3.12.
2. Logs in to GitHub Container Registry.
3. Starts the image tagged with the current commit SHA as a container on port 3000.
4. Runs `scripts/healthcheck.py`, which calls the `/health` endpoint and retries up to 10 times with a 3-second delay.
5. Prints the container logs if the check fails.

The script exits with code 0 if the application responds with HTTP 200, and with code 1 otherwise, which fails the pipeline.

Run the script manually against any running instance:

```bash
python3 scripts/healthcheck.py http://localhost:3000/health
```

The script uses only the Python standard library, so nothing needs to be installed.

## Kubernetes Deployment

The `k8s/app.yaml` file defines:

- A **Deployment** that runs 3 replicas of the application image from GHCR.
- A **readiness probe** on `/health`, so traffic is only sent to pods that are ready.
- A **liveness probe** on `/health`, so Kubernetes restarts a container that stops responding.
- A **Service** that exposes the pods inside the cluster on port 80, forwarding to container port 3000.

The deployment was tested on a local [kind](https://kind.sigs.k8s.io/) cluster running on the Ubuntu VM.

> The GHCR package must be set to **public** (GitHub profile, Packages, package settings, Change visibility), otherwise the cluster cannot pull the image.

### Create the cluster and deploy

```bash
kind create cluster --name devops-lab
kubectl get nodes

kubectl apply -f k8s/app.yaml
kubectl get pods
```

All 3 pods should reach `1/1 Running`.

### Access the application

```bash
kubectl port-forward service/cicd-app 8080:80
```

Then open `http://localhost:8080` or run `curl http://localhost:8080/health`.

<!-- Add a screenshot of `kubectl get pods` to docs/images/ and uncomment the line below:
![kubectl get pods](docs/images/kubectl-get-pods.png)
-->

### Operations tested

**Self-healing:** deleting a pod causes Kubernetes to create a replacement automatically.

```bash
kubectl delete pod <pod-name>
kubectl get pods
```

**Scaling:**

```bash
kubectl scale deployment cicd-app --replicas=5
kubectl scale deployment cicd-app --replicas=3
```

**Rolling restart and rollback:**

```bash
kubectl rollout restart deployment cicd-app
kubectl rollout status deployment cicd-app
kubectl rollout history deployment cicd-app
kubectl rollout undo deployment cicd-app
```

### Clean up

```bash
kubectl delete -f k8s/app.yaml
kind delete cluster --name devops-lab
```

## Pulling the Latest Docker Image

Download the latest published image:

```bash
docker pull ghcr.io/vindyacharuni/automated-multi-environment-cicd:latest
```

After pulling the image, recreate the relevant Compose containers to run the updated application.

For example, production:

```bash
docker compose -p automated-cicd-prod -f docker-compose.yml up -d --force-recreate
```

Development:

```bash
docker compose -p automated-cicd-dev -f docker-compose.yml -f docker-compose.dev.yml up -d --force-recreate
```

## Learning Outcomes

Through this project, I gained practical experience with:

- Linux environment configuration and basic administration.
- Docker image creation and container management.
- Docker Compose and multi-environment configuration.
- Automated application testing.
- Git and GitHub version control.
- GitHub Actions workflow configuration and multi-job pipelines.
- CI/CD pipeline implementation.
- Docker image publishing and versioning using GHCR.
- Writing a Python script to automate health verification in a pipeline.
- Deploying to Kubernetes with replicas, readiness and liveness probes.
- Scaling, self-healing, rolling restarts, and rollbacks with kubectl.
- Environment variables and container networking.
- Running containerized applications on Ubuntu Linux.

## Future Improvements

Planned enhancements include:

- Automating deployment to the Ubuntu VM after successful image publishing.
- Implementing secure deployment using SSH and GitHub Actions secrets.
- Automating Kubernetes deployments from the pipeline.
- Provisioning cloud infrastructure on AWS using Terraform.
- Adding environment-specific deployment workflows.
- Adding monitoring and centralized logging.
- Implementing improved release management.
- Integrating additional security and vulnerability scanning.

## Author

**Vindya Wickramathilaka**

Software Engineering Undergraduate  
University of Kelaniya, Sri Lanka

GitHub: https://github.com/vindyacharuni

---

*This project is continuously evolving as I explore practical DevOps practices and improve my understanding of CI/CD automation, containerization, and deployment workflows.*
