# Multi-AZ Cloud Orders CRUD Application (Flask + Docker + Amazon RDS)

A containerized Python web application supporting full **CRUD (Create, Read, Update, Delete)** operations via both a browser UI and a JSON REST API. Built to run locally with SQLite and deploy on AWS (EC2 / ECS Fargate) connected to **Amazon RDS PostgreSQL** over verified SSL/TLS (`verify-full`).

## Architecture
- **Compute Layer:** Dockerized Flask + Gunicorn (`gthread` workers, non-root container user) deployed in a public VPC subnet.
- **Database Layer:** Managed PostgreSQL on Amazon RDS isolated inside private subnets (`10.0.3.0/24`, `10.0.4.0/24`).
- **Network Security:** Least-privilege Security Group chaining (`App Host SG -> Private RDS SG on Port 5432`) + encrypted in-transit connections using the AWS RDS global CA bundle (`sslmode=verify-full`).

## Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Container health check & hostname |
| `GET, POST` | `/orders` | Browser HTML UI to view and create orders |
| `POST` | `/orders/<id>/update` | Update an existing order's item or quantity |
| `POST` | `/orders/<id>/delete` | Delete an order |
| `GET, POST` | `/api/orders` | JSON REST API to list or create orders |
| `PUT, DELETE` | `/api/orders/<id>` | JSON REST API to update or delete an order |

## 1. Run Locally (VS Code)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app "app:create_app()" run --port 8000 --debug
```
Open `http://localhost:8000/orders` in your browser.

## 2. Deploy on AWS EC2 with Amazon RDS
```bash
# 1. Clone repository on EC2
git clone https://github.com<YOUR-USERNAME>/orders-crud-app.git
cd orders-crud-app

# 2. Download AWS RDS global SSL root certificate bundle
curl -sS https://amazonaws.com -o global-bundle.pem

# 3. Build production Docker image
docker build -t orders-crud-app:v1 .

# 4. Run container connected to RDS
read -s -p "Enter RDS Password: " DB_PASS && echo ""
docker run -d --name orders-web --restart unless-stopped \
  -p 8000:8000 \
  -e DB_HOST="<YOUR-RDS-ENDPOINT>" \
  -e DB_PORT="5432" \
  -e DB_NAME="postgres" \
  -e DB_USER="postgres" \
  -e DB_PASS="\$DB_PASS" \
  orders-crud-app:v1
```

## Teardown Checklist (Avoid AWS Charges)
1. Stop & remove container on EC2 (`docker rm -f orders-web`) and terminate the EC2 instance.
2. Delete the RDS database instance/cluster (choose **No** for final snapshot).
