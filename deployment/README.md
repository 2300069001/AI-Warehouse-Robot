# Deployment

**Status: written, not built or run.** Docker isn't installed in this
environment, so none of the Dockerfiles or `docker-compose.yml` have been
built or tested — verify with `docker compose up --build` before relying on
them. No AWS deployment has been performed and no AWS credentials were
used or requested; this is documentation for the user to act on themselves,
not something done on their behalf.

## Local (Docker Compose)

```bash
docker compose up --build
```

Starts Postgres, the FastAPI backend (port 8000), and the React frontend
served via nginx (port 5173).

## AWS deployment options (documentation only)

Pick based on how much operational overhead you want:

### Option A — simplest: EC2 + Docker Compose
Provision a single EC2 instance (e.g. `t3.medium`), install Docker, `git
clone` this repo, run `docker compose up -d`. Put an Elastic IP or Route 53
record in front of it. Cheapest and simplest; no auto-scaling, single point
of failure — fine for a portfolio/demo deployment, not for production
warehouse ops.

### Option B — managed containers: ECS Fargate
- Push `backend` and `frontend` images to ECR.
- Define an ECS Fargate service per image (no EC2 instances to manage).
- RDS PostgreSQL (managed) instead of the Docker Compose Postgres container
  — set `DATABASE_URL` accordingly via ECS task environment variables or
  Secrets Manager.
- Application Load Balancer in front of both services; frontend serves
  static files, backend handles `/api` and `/ws`.
- This is the recommended path for anything beyond a demo — managed
  scaling, health checks, and rolling deploys.

### Option C — serverless-leaning: S3 + CloudFront (frontend) + App Runner (backend)
- Frontend: `npm run build`, upload `dist/` to an S3 bucket, serve via
  CloudFront (cheap, fast, no server to manage for static assets).
- Backend: AWS App Runner pointed at the ECR image — simpler than ECS for
  a single backend service, less configuration than Fargate+ALB.
- RDS PostgreSQL as in Option B.

## What none of this covers yet

- **CI/CD** — no GitHub Actions workflow exists yet to build/push images on
  push to main. Add `.github/workflows/deploy.yml` once an AWS target is
  actually chosen and credentials are set up as repo secrets (never commit
  AWS keys to the repo).
- **TLS/HTTPS** — none of the options above set up a certificate; use ACM
  (AWS Certificate Manager) with the ALB/CloudFront in front.
- **Secrets** — `DATABASE_URL` and any future API keys should go through
  AWS Secrets Manager or SSM Parameter Store in production, not plain
  environment variables in a committed compose file.
