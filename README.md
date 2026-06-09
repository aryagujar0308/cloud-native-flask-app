docker compose up --build# ☁️ CloudDash — Cloud-Native Dockerized Web Application on AWS EC2

A production-style Flask web application containerized with Docker and deployed on AWS EC2 (Ubuntu). Built as a hands-on cloud infrastructure project demonstrating core DevOps and AWS concepts.

---

## 📁 Project Structure

```
cloud-native-flask-app/
├── app/
│   ├── app.py                  # Flask application (routes, logic)
│   ├── requirements.txt        # Python dependencies
│   └── templates/
│       └── index.html          # Professional dashboard UI
├── nginx/
│   └── nginx.conf              # Nginx reverse proxy config
├── Dockerfile                  # Docker image definition
├── docker-compose.yml          # Multi-container orchestration
├── .gitignore
└── README.md                   # This file
```

---

## 🏗️ Infrastructure Architecture

```
                        ┌─────────────────────────────────────────┐
                        │              AWS Cloud                  │
                        │                                         │
  User / Browser        │   ┌──────────────────────────────┐      │
       │                │   │        Security Group         │      │
       │  HTTP :80      │   │   Port 22  (SSH)  ✓ open     │      │
       └───────────────►│   │   Port 80  (HTTP) ✓ open     │      │
                        │   │   Port 5000(App)  ✓ open     │      │
                        │   └──────────────┬───────────────┘      │
                        │                  │                       │
                        │   ┌──────────────▼───────────────┐      │
                        │   │       EC2 Instance            │      │
                        │   │       Ubuntu 22.04            │      │
                        │   │                               │      │
                        │   │  ┌────────────────────────┐  │      │
                        │   │  │   Docker Engine        │  │      │
                        │   │  │                        │  │      │
                        │   │  │  ┌──────────────────┐  │  │      │
                        │   │  │  │  Nginx Container  │  │  │      │
                        │   │  │  │  (Reverse Proxy)  │  │  │      │
                        │   │  │  │   Port: 80        │  │  │      │
                        │   │  │  └────────┬─────────┘  │  │      │
                        │   │  │           │             │  │      │
                        │   │  │  ┌────────▼─────────┐  │  │      │
                        │   │  │  │  Flask Container  │  │  │      │
                        │   │  │  │  (Gunicorn WSGI)  │  │  │      │
                        │   │  │  │   Port: 5000      │  │  │      │
                        │   │  │  └──────────────────┘  │  │      │
                        │   │  └────────────────────────┘  │      │
                        │   └──────────────────────────────┘      │
                        └─────────────────────────────────────────┘
```

---

## 🚀 Local Setup (Test Before AWS Deployment)

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/cloud-native-flask-app.git
cd cloud-native-flask-app

# Run with Docker Compose (recommended)
docker-compose up --build

# Or run Flask directly (no Docker)
cd app
pip install -r requirements.txt
python app.py
```

Open: http://localhost:80 (with Nginx) or http://localhost:5000 (direct Flask)

---

## ☁️ AWS Deployment Guide — Step by Step

### Step 1: Launch an EC2 Instance

1. Log in to **AWS Console** → go to **EC2 → Instances → Launch Instance**
2. **Name:** `clouddash-server`
3. **AMI (OS):** Ubuntu Server 22.04 LTS (Free Tier Eligible)
4. **Instance Type:** `t2.micro` (Free Tier — 1 vCPU, 1GB RAM)
5. **Key Pair:** Click **"Create new key pair"**
   - Name: `clouddash-key`
   - Type: RSA
   - Format: `.pem` (for Linux/Mac) or `.ppk` (for Windows PuTTY)
   - Download and **save securely** — you cannot download it again!
6. Click **Launch Instance**

---

### Step 2: Configure Security Groups

Security Groups act as a virtual firewall for your EC2 instance.

1. In EC2 → select your instance → **Security** tab → click the Security Group
2. Click **Edit Inbound Rules** → Add the following:

| Type  | Protocol | Port  | Source    | Purpose             |
|-------|----------|-------|-----------|---------------------|
| SSH   | TCP      | 22    | My IP     | Remote login        |
| HTTP  | TCP      | 80    | 0.0.0.0/0 | Web traffic (Nginx) |
| Custom TCP | TCP | 5000 | 0.0.0.0/0 | Flask app direct  |

3. Click **Save Rules**

> ⚠️ For SSH, always use "My IP" — never open port 22 to 0.0.0.0/0 in production.

---

### Step 3: SSH Into Your EC2 Instance

```bash
# Fix permissions on your .pem file (required on Linux/Mac)
chmod 400 clouddash-key.pem

# Connect via SSH (replace with your EC2 Public IP)
ssh -i clouddash-key.pem ubuntu@<YOUR_EC2_PUBLIC_IP>
```

> 💡 Find your Public IP in EC2 Console → Instances → your instance → "Public IPv4 address"

---

### Step 4: Install Docker on Ubuntu

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install required dependencies
sudo apt install -y ca-certificates curl gnupg

# Add Docker's official GPG key
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
  sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# Add Docker repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin

# Add ubuntu user to docker group (avoid using sudo each time)
sudo usermod -aG docker ubuntu

# Apply group change without logout
newgrp docker

# Verify Docker is working
docker --version
docker run hello-world
```

---

### Step 5: Clone Your GitHub Repository

```bash
# Install git
sudo apt install -y git

# Clone your project
git clone https://github.com/YOUR_USERNAME/cloud-native-flask-app.git

# Enter the project directory
cd cloud-native-flask-app
```

---

### Step 6: Build and Run With Docker Compose

```bash
# Build images and start containers in background
docker compose up --build -d

# Check running containers
docker ps

# View application logs
docker compose logs -f

# Check the health endpoint
curl http://localhost:5000/health
```

---

### Step 7: Verify in Browser

Open your browser and visit:

```
http://<YOUR_EC2_PUBLIC_IP>        ← Nginx (port 80)
http://<YOUR_EC2_PUBLIC_IP>:5000   ← Flask direct
http://<YOUR_EC2_PUBLIC_IP>/health ← Health check JSON
```

✅ You should see the CloudDash dashboard with your EC2 hostname and server time.

---

### Useful Docker Commands

```bash
# Stop all containers
docker compose down

# Rebuild after code changes
docker compose up --build -d

# View logs
docker compose logs web
docker compose logs nginx

# Enter running container (for debugging)
docker exec -it clouddash-app bash

# Remove all stopped containers + images
docker system prune -a
```

---

## 📊 API Endpoints

| Endpoint  | Method | Response         | Description              |
|-----------|--------|------------------|--------------------------|
| `/`       | GET    | HTML page        | Main dashboard UI        |
| `/health` | GET    | JSON             | Health check status      |
| `/info`   | GET    | JSON             | System & app information |

### `/health` Response Example

```json
{
  "status": "healthy",
  "application": "CloudDash",
  "version": "1.0.0",
  "environment": "Production",
  "hostname": "ip-172-31-xx-xx",
  "server_time": "2024-01-15 10:30:45 UTC",
  "checks": {
    "flask": "ok",
    "docker": "ok",
    "network": "ok"
  }
}
```

---

## 🎓 Interview Preparation

### Why EC2 Was Used

EC2 (Elastic Compute Cloud) provides resizable virtual servers in the cloud. It was chosen because:
- Full control over the operating system and runtime environment
- Easy to configure Security Groups (firewall rules)
- Free Tier eligible (`t2.micro`) — great for learning and demos
- Supports any software stack via SSH access
- Foundation of most real-world AWS deployments

### Why Docker Was Used

Docker packages the application and all its dependencies into a portable container:
- **Portability:** "Works on my machine" problem is eliminated. Same image runs locally and on EC2.
- **Isolation:** Each container is isolated from the host OS
- **Consistency:** Same Python version, same libraries, everywhere
- **Easy deployment:** One command (`docker compose up`) to run everything
- **Industry standard:** Used in virtually every modern cloud deployment

### Why Ubuntu 22.04 LTS Was Chosen

- **LTS (Long Term Support):** Security patches until 2027 — stable for production
- **Wide adoption:** Most DevOps tools, Docker guides, and tutorials target Ubuntu
- **Package availability:** `apt` package manager has the latest versions of everything needed
- **AWS recommended:** Ubuntu is one of AWS's featured AMIs with optimized kernels
- **Free Tier eligible:** `t2.micro` with Ubuntu has zero cost in the first 12 months

### How Security Groups Work

Security Groups are stateful virtual firewalls at the instance level:
- **Inbound rules:** What traffic is ALLOWED into the instance (whitelist-only)
- **Outbound rules:** What traffic can LEAVE the instance (default: allow all)
- **Stateful:** If inbound traffic is allowed, the response is automatically allowed
- **No explicit deny:** Anything not in the inbound rules is blocked by default

Example: Port 22 allows SSH only from your IP. Port 80 allows web traffic from anywhere.

### How the Application Is Accessed Publicly

1. User types `http://<EC2-PUBLIC-IP>` in browser
2. Request hits AWS's internet gateway → routed to EC2's public IP
3. Security Group checks: Is port 80 allowed? ✅ Yes
4. Nginx container (port 80) receives the request
5. Nginx reverse-proxies it to Flask (port 5000) inside Docker
6. Flask processes the request, returns HTML
7. Response travels back the same path to the user's browser

### What Would Happen If EC2 Crashes

- The application would become completely unavailable (single point of failure)
- To fix this for production:
  - **Auto Scaling Group (ASG):** Automatically launch a replacement EC2 instance
  - **Elastic Load Balancer (ELB):** Distribute traffic across multiple instances
  - **Multi-AZ deployment:** Run instances in multiple Availability Zones
  - **RDS Multi-AZ:** If using a database, replicate it automatically
- This is why cloud architecture uses redundancy at every layer

### How Auto Scaling Could Be Added

1. Create an **AMI (Amazon Machine Image)** of the current EC2 instance
2. Create a **Launch Template** using that AMI
3. Create an **Auto Scaling Group (ASG)** with:
   - Minimum: 1 instance, Maximum: 3 instances, Desired: 2
4. Set **Scaling Policy:**
   - Scale OUT: When CPU > 70% for 2 minutes → add 1 instance
   - Scale IN: When CPU < 30% for 5 minutes → remove 1 instance
5. Attach an **Application Load Balancer (ALB)** to the ASG
6. Traffic is distributed automatically across all healthy instances

### How a Load Balancer Could Be Added

1. Create an **Application Load Balancer (ALB)** in EC2 Console
2. Configure **Target Group:** health check path = `/health`, port = 80
3. Register EC2 instances into the Target Group
4. Point your domain (Route 53) to the ALB's DNS name
5. ALB monitors `/health` — if an instance fails health check, it stops sending traffic
6. ALB distributes requests using round-robin or least-connections algorithm

### How CloudWatch Could Monitor the Application

CloudWatch is AWS's native monitoring and observability service:

**Metrics (automatic, free):**
- EC2 CPU utilization, network in/out, disk I/O
- Container-level metrics via CloudWatch Container Insights

**Custom Metrics (application-level):**
- Request count per minute
- Error rate (HTTP 5xx responses)
- Response time (p50, p95, p99)

**Logs:**
- Stream application logs with CloudWatch Logs Agent
- Create **Log Groups** for Flask logs, Nginx access logs
- Use **Metric Filters** to count errors in logs and trigger alarms

**Alarms:**
- Alert via SNS (email/SMS) if CPU > 80%
- Alert if health check fails 3 times in a row
- Alert if error rate exceeds 5%

**Dashboard:**
- Create a CloudWatch Dashboard with real-time graphs for all metrics

---

## 💼 Resume Section

### Resume Bullet Points

- **Deployed a cloud-native Flask web application on AWS EC2 (Ubuntu 22.04) using Docker and Nginx as a reverse proxy, demonstrating end-to-end cloud infrastructure setup including Security Group configuration, SSH access, and container orchestration.**

- **Containerized a Python Flask application using Docker with a multi-service architecture (Flask + Nginx), reducing deployment complexity and ensuring environment consistency across local and cloud environments.**

- **Implemented a RESTful health check API endpoint (`/health`) and live system metrics dashboard displaying hostname, server time, and deployment status — simulating real-world production monitoring practices on AWS EC2.**

### Project Summary (for Resume Profile or LinkedIn)

> Built and deployed "CloudDash," a cloud-native web application using Python Flask, Docker, and AWS EC2. The project demonstrates practical knowledge of cloud infrastructure including EC2 instance setup, Security Group configuration, Docker containerization, Nginx reverse proxying, and Linux server administration. Implemented health check endpoints following industry-standard practices and documented the full deployment pipeline from GitHub to production.

### Technologies Used

`Python` · `Flask` · `Docker` · `Docker Compose` · `AWS EC2` · `Ubuntu 22.04` · `Nginx` · `Gunicorn` · `GitHub` · `AWS CloudWatch (conceptual)` · `AWS Security Groups` · `SSH`

---

## ❓ 30 Interview Questions & Answers

### 🔵 AWS & EC2 Fundamentals

**Q1. What is EC2 and why is it used?**
> EC2 (Elastic Compute Cloud) is a service that provides resizable virtual servers (instances) in AWS. It's used when you need full control over the OS, runtime, and software stack. Unlike managed services, EC2 lets you install anything — including Docker — and configure it exactly as needed.

**Q2. What is a Security Group and how does it work?**
> A Security Group is a stateful virtual firewall attached to EC2 instances. It has inbound and outbound rules. Inbound rules are a whitelist — only explicitly allowed traffic reaches the instance. Because it's stateful, if an inbound connection is allowed, its reply traffic is automatically allowed without needing an outbound rule.

**Q3. What is an AMI (Amazon Machine Image)?**
> An AMI is a pre-configured template used to launch EC2 instances. It contains the OS, software, and configuration. We used the Ubuntu 22.04 LTS AMI. You can also create custom AMIs from your configured instance to launch identical copies quickly.

**Q4. What is the difference between a Public IP and an Elastic IP in EC2?**
> A Public IP is dynamically assigned and **changes** every time the instance stops and starts. An Elastic IP is a static public IP that you reserve and stays attached to your instance even after restarts. For production, you'd use an Elastic IP or a Load Balancer DNS name to ensure a stable address.

**Q5. What is a Key Pair and why is it needed?**
> A Key Pair consists of a public key (stored on EC2) and a private key (.pem file, downloaded to you). SSH uses asymmetric cryptography — your private key authenticates you without a password. You must protect the .pem file; if lost, there's no way to recover it.

**Q6. What is a VPC and how does EC2 use it?**
> A VPC (Virtual Private Cloud) is a logically isolated section of the AWS network. Every EC2 instance runs inside a VPC. By default, AWS provides a default VPC with public subnets. Security Groups, Route Tables, and Internet Gateways are all components within a VPC.

**Q7. What is an Internet Gateway in AWS?**
> An Internet Gateway is a horizontally-scaled, redundant VPC component that allows communication between your VPC and the internet. Without an Internet Gateway attached to your VPC, EC2 instances in public subnets cannot receive or send internet traffic.

**Q8. What is the difference between t2.micro and t2.medium?**
> Both are EC2 instance types in the T2 "burstable" family. `t2.micro` has 1 vCPU and 1GB RAM — free-tier eligible. `t2.medium` has 2 vCPUs and 4GB RAM. T2 instances use CPU credits — they accumulate credits when idle and spend them during CPU-intensive tasks.

---

### 🐳 Docker Questions

**Q9. What is Docker and why was it used in this project?**
> Docker is a containerization platform that packages an application with all its dependencies into a portable unit called a container. It was used here to ensure the Flask app runs identically in any environment — local laptop or EC2 — eliminating "works on my machine" issues.

**Q10. What is the difference between a Docker Image and a Docker Container?**
> An image is a read-only blueprint (like a class in OOP). A container is a running instance of that image (like an object). You build images from Dockerfiles and create containers from images. Multiple containers can run from the same image.

**Q11. What does this Dockerfile line mean: `FROM python:3.11-slim`?**
> It sets the base image. `python:3.11-slim` is an official Python image with Python 3.11 installed, based on a minimal Debian OS ("slim" means non-essential packages are removed, making the image smaller and more secure).

**Q12. Why is `COPY requirements.txt .` done before `COPY . .`?**
> This leverages Docker's layer caching. Each Dockerfile instruction creates a layer. If `requirements.txt` hasn't changed, Docker reuses the cached layer for `pip install`, skipping the slow dependency installation step. This makes rebuilds much faster during development.

**Q13. What is Gunicorn and why was it used instead of Flask's built-in server?**
> Gunicorn is a production-grade WSGI server. Flask's built-in server is single-threaded and not designed for concurrent production traffic. Gunicorn handles multiple concurrent requests using worker processes, making it suitable for real deployments.

**Q14. What is Docker Compose and what does it solve?**
> Docker Compose is a tool for defining and running multi-container Docker applications using a YAML file (`docker-compose.yml`). Without it, you'd run multiple `docker run` commands manually and manage networking yourself. Compose handles container creation, networking, and startup order automatically.

**Q15. What does `restart: unless-stopped` do in Docker Compose?**
> It's a restart policy. The container will automatically restart if it crashes or if the Docker daemon restarts (e.g., after EC2 reboots), unless you explicitly stopped it with `docker stop`. This ensures the app stays running after unexpected restarts.

**Q16. What is a Docker volume and when would you use one?**
> A Docker volume is a way to persist data outside the container's lifecycle. Since containers are ephemeral (data is lost when they're deleted), volumes store data on the host filesystem. You'd use volumes for databases, logs, or uploaded files that must survive container restarts.

---

### 🐍 Flask & Application Questions

**Q17. What is Flask and why was it chosen?**
> Flask is a lightweight Python web microframework. It was chosen because it's simple to learn, requires minimal boilerplate, and is sufficient for a REST API + HTML dashboard. For a small project like this, Flask is far more appropriate than Django or FastAPI.

**Q18. What does the `/health` endpoint do and why is it important?**
> The `/health` endpoint returns a JSON response indicating the application's current status. It's used by load balancers (like AWS ALB) to determine if an instance is healthy. If the endpoint stops returning 200 OK, the load balancer stops sending traffic to that instance.

**Q19. What is a REST API?**
> REST (Representational State Transfer) is an architectural style for web APIs. It uses standard HTTP methods: GET (retrieve), POST (create), PUT (update), DELETE (remove). Our `/health` and `/info` endpoints are REST API endpoints that return JSON data over HTTP GET requests.

**Q20. Why use `0.0.0.0` as the host in Flask?**
> By default, Flask binds to `127.0.0.1` (localhost), meaning only processes on the same machine can reach it. Binding to `0.0.0.0` tells Flask to listen on all network interfaces, making it accessible from outside the container or server.

---

### ⚙️ Architecture & Concepts

**Q21. What is Nginx and why was it placed in front of Flask?**
> Nginx is a high-performance web server and reverse proxy. It sits in front of Flask and forwards requests to it. Benefits: handles SSL/HTTPS termination, serves static files efficiently, provides load balancing, and protects Flask from direct internet exposure. This is a standard production pattern.

**Q22. What is a reverse proxy?**
> A reverse proxy accepts client requests and forwards them to backend servers, then returns the server's response to the client. The client never directly communicates with the backend. Nginx acts as the reverse proxy here — clients talk to Nginx on port 80, which proxies to Flask on port 5000.

**Q23. What is the difference between horizontal and vertical scaling?**
> **Vertical scaling** (scale up): Make the existing server bigger — e.g., upgrade from `t2.micro` to `t2.large`. Has limits (you can only go so big). **Horizontal scaling** (scale out): Add more servers running the same application. AWS Auto Scaling Groups do this automatically. Horizontal is preferred for cloud-native apps.

**Q24. What is AWS CloudWatch?**
> CloudWatch is AWS's monitoring and observability service. It collects metrics (CPU, memory, network), stores logs, and lets you set alarms. For example, you can alarm when CPU > 80% and trigger Auto Scaling to add more instances. It's the primary way to monitor the health of AWS resources.

**Q25. What is an Auto Scaling Group (ASG)?**
> An ASG automatically manages a group of EC2 instances. It uses scaling policies to add instances when demand increases and remove them when demand decreases. It ensures a minimum number of healthy instances are always running, providing both high availability and cost optimization.

**Q26. What is an Elastic Load Balancer (ELB)?**
> ELB automatically distributes incoming traffic across multiple EC2 instances. Application Load Balancer (ALB) operates at Layer 7 (HTTP/HTTPS) and can route based on URL paths. It also performs health checks and stops sending traffic to unhealthy instances.

**Q27. How would you make this application highly available?**
> Deploy it across multiple Availability Zones using an Auto Scaling Group behind an Application Load Balancer. The ALB health-checks each instance using `/health`. If an instance fails, ASG replaces it and ALB routes traffic to healthy instances only. For the database layer, use RDS with Multi-AZ replication.

**Q28. What is the difference between a Public Subnet and a Private Subnet?**
> A **public subnet** has a route to the Internet Gateway — instances in it can have public IPs and be directly accessible from the internet. A **private subnet** has no internet route — instances are not directly reachable. In production, web servers go in public subnets; databases go in private subnets.

**Q29. What would you change to make this project production-ready?**
> Multiple improvements:
> 1. Use an Elastic IP or Route 53 domain instead of a raw public IP
> 2. Add HTTPS/SSL using AWS Certificate Manager + ALB
> 3. Move to an Auto Scaling Group with ALB for high availability
> 4. Add CloudWatch alarms for CPU, errors, and health check failures
> 5. Use environment variables / AWS Secrets Manager for secrets
> 6. Set up a CI/CD pipeline (GitHub Actions) for automated deployment
> 7. Store logs in CloudWatch Logs for centralized log management

**Q30. Explain the full request flow when a user visits your application.**
> 1. User enters `http://<EC2-IP>` in browser
> 2. DNS resolves EC2's public IP
> 3. Request reaches AWS Internet Gateway → routed to EC2
> 4. Security Group checks: port 80 allowed → passes
> 5. Nginx container (port 80) receives request
> 6. Nginx reverse-proxies to Flask container (port 5000) via Docker's internal network
> 7. Flask's `/` route runs Python code — gathers hostname, time, system info
> 8. Flask renders the HTML template with dynamic data
> 9. Response travels back: Flask → Nginx → EC2 → Internet → User's browser
> 10. Browser renders the CloudDash dashboard

---

## ⚡ Quick Reference Card

```bash
# Start the app
docker compose up --build -d

# Stop the app
docker compose down

# Check status
docker ps

# View logs
docker compose logs -f

# Health check
curl http://localhost/health
```

---

*Project built for AWS Cloud Infrastructure interview preparation.*
*Stack: Python · Flask · Docker · Nginx · AWS EC2 · Ubuntu 22.04*
