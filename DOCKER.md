# Docker Quick Reference

Quick reference for common Docker operations with the drug server.

## Development

### Start all services

```bash
docker-compose up -d
```

### View logs

```bash
# All services
docker-compose logs -f

# Just the app
docker-compose logs -f app

# Just Neo4j
docker-compose logs -f neo4j
```

### Stop all services

```bash
docker-compose down
```

### Restart a service

```bash
docker-compose restart app
```

### Rebuild after code changes

```bash
docker-compose up -d --build
```

## Production

### Build production image

```bash
docker build -t drug-server:latest .
docker build -t drug-server:v1.0.0 .  # With version tag
```

### Run production container

```bash
docker run -d \
  --name drug-server \
  -p 5000:5000 \
  --env-file .env \
  -v $(pwd)/build:/app/build:ro \
  -v $(pwd)/data:/app/data:ro \
  --restart unless-stopped \
  drug-server:latest
```

### Push to registry

```bash
# Docker Hub
docker tag drug-server:latest username/drug-server:latest
docker push username/drug-server:latest

# AWS ECR
aws ecr get-login-password --region us-east-2 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-2.amazonaws.com
docker tag drug-server:latest <account>.dkr.ecr.us-east-2.amazonaws.com/drug-server:latest
docker push <account>.dkr.ecr.us-east-2.amazonaws.com/drug-server:latest
```

## Debugging

### Shell into running container

```bash
docker-compose exec app bash
docker exec -it drug-server bash  # If not using compose
```

### Check environment variables

```bash
docker-compose exec app env
```

### Test Neo4j connection from app container

```bash
docker-compose exec app python -c "
from neo4j import GraphDatabase
import os
driver = GraphDatabase.driver(
    os.getenv('NEO4J_URI'),
    auth=(os.getenv('NEO4J_USER'), os.getenv('NEO4J_PASSWORD'))
)
driver.verify_connectivity()
print('Connected!')
"
```

### View container resource usage

```bash
docker stats
```

## Maintenance

### Clean up stopped containers

```bash
docker-compose down --remove-orphans
```

### Clean up images

```bash
docker image prune
docker image prune -a  # Remove all unused images
```

### Clean up volumes (CAUTION: deletes data)

```bash
docker-compose down -v  # Removes named volumes
```

### Backup Neo4j data

```bash
docker-compose exec neo4j neo4j-admin dump --database=neo4j --to=/tmp/backup.dump
docker cp drug_server_neo4j:/tmp/backup.dump ./neo4j-backup-$(date +%Y%m%d).dump
```

### Restore Neo4j data

```bash
docker cp ./neo4j-backup.dump drug_server_neo4j:/tmp/backup.dump
docker-compose exec neo4j neo4j-admin load --from=/tmp/backup.dump --database=neo4j --force
```

## Health Checks

### Check if services are healthy

```bash
docker-compose ps
```

### Manual health check

```bash
curl http://localhost:5000/hello
curl http://localhost:7474  # Neo4j browser
```

### Check container health status

```bash
docker inspect --format='{{.State.Health.Status}}' drug_server_app
```

## Logs and Debugging

### Follow logs with timestamps

```bash
docker-compose logs -f -t app
```

### Get last 100 lines

```bash
docker-compose logs --tail=100 app
```

### Search logs

```bash
docker-compose logs app | grep ERROR
docker-compose logs app | grep -i "neo4j"
```

## Development Workflow

### 1. Start fresh environment

```bash
docker-compose down -v
docker-compose up -d
docker-compose logs -f
```

### 2. Make code changes

Code is mounted as volume, changes reflect immediately (may need restart)

### 3. Restart app to pick up changes

```bash
docker-compose restart app
```

### 4. Rebuild if dependencies changed

```bash
docker-compose build app
docker-compose up -d app
```

## Environment Variables

### Override environment variables temporarily

```bash
NEO4J_URI=neo4j://other-host:7687 docker-compose up app
```

### Use different env file

```bash
docker-compose --env-file .env.production up -d
```

## Networking

### Access Neo4j from host

```
bolt://localhost:7687
http://localhost:7474
```

### Access from other containers

```
neo4j://neo4j:7687  (using service name)
```

### Inspect network

```bash
docker network inspect drug_server_network
```

## Performance

### Limit container resources

Edit docker-compose.yml:

```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: "2"
          memory: 2G
        reservations:
          cpus: "1"
          memory: 1G
```

### Monitor resource usage

```bash
docker stats drug_server_app drug_server_neo4j
```
