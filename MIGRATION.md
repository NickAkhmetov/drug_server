# Migration Guide: Legacy to Modern Drug Server

This guide helps you migrate from the legacy Python 3.7 AWS Elastic Beanstalk setup to the modern Python 3.14 Docker-based deployment.

## Overview of Changes

| Component             | Old                   | New                          |
| --------------------- | --------------------- | ---------------------------- |
| Python Version        | 3.7                   | 3.14                         |
| Dependency Management | requirements.txt      | pyproject.toml + uv          |
| Configuration         | Hardcoded + mykeys.py | Environment variables (.env) |
| Neo4j Connection      | bolt:// protocol      | neo4j:// protocol            |
| Flask Version         | 1.1.2                 | 3.0+                         |
| Deployment            | AWS Elastic Beanstalk | Docker + Docker Compose      |
| Neo4j Driver          | 4.2.1                 | 5.25+                        |

## Migration Steps

### 1. Update Python Environment

**Old way:**

```bash
conda env create -n drug_server -f requirements.txt
conda activate drug_server
```

**New way:**

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv pip install -e .
```

### 2. Configure Environment Variables

**Old way:**

- Database credentials in `mykeys.py` (git-ignored)
- Hardcoded URLs in source files
- Command-line arguments

**New way:**
Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```bash
# Database (replace with your values from mykeys.py)
NEO4J_URI=neo4j://your-host:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
NEO4J_DATABASE=neo4j

# Server settings
FLASK_ENV=development
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
```

### 3. Update Code That Used mykeys.py

**Old code (database.py):**

```python
from mykeys import get_keys

def __init__(self, server, password, user, datapath, database):
    (host_name, user, password, datapath, database) = get_keys(server, password, user, datapath, database)
    # ...
```

**New code (already updated):**

```python
# Configuration loaded from environment via Flask config
config = current_app.config
uri = config.get('NEO4J_URI', 'neo4j://localhost:7687')
user = config.get('NEO4J_USER', 'neo4j')
password = config.get('NEO4J_PASSWORD', '')
```

### 4. Deployment Migration

#### Old: AWS Elastic Beanstalk

```bash
eb init -p python-3.6 drug-server --region us-east-2
eb create flask-env
eb deploy
```

#### New: Docker Deployment

**Local development:**

```bash
docker-compose up -d
```

**Production deployment:**

```bash
# Build image
docker build -t drug-server:latest .

# Run with environment file
docker run -d \
  -p 5000:5000 \
  --env-file .env \
  -v $(pwd)/build:/app/build:ro \
  -v $(pwd)/data:/app/data:ro \
  drug-server:latest
```

**Deploy to cloud (any Docker-compatible platform):**

- AWS ECS/Fargate
- Google Cloud Run
- Azure Container Instances
- Kubernetes
- Fly.io, Railway, Render, etc.

### 5. Neo4j Connection Updates

**Old connection string:**

```python
uri = "bolt://{host}:{port}".format(host=host_name, port=7687)
driver = GraphDatabase.driver(uri, auth=(user, password), encrypted=False)
```

**New connection string:**

```python
uri = "neo4j://{host}:{port}".format(host=host_name, port=7687)
driver = GraphDatabase.driver(uri, auth=(user, password))
```

The `encrypted=False` parameter is no longer needed in Neo4j 5.x driver.

### 6. Directory Structure for Docker

The new setup expects these directories to be mounted as volumes:

```
/app/build/       -> Frontend build files
/app/data/        -> Data files
/app/build/static/ -> Static assets
```

Make sure these directories exist and contain your application data before running Docker.

### 7. Database Configuration Migration

**Old hardcoded values (database.py):**

```python
k1 = 12   # root children limit
k2 = 7    # hop-1 children limit
top_n = 50  # top predictions
```

**New environment-based (in .env):**

```bash
DB_ROOT_CHILDREN_LIMIT=500
DB_HOP1_CHILDREN_LIMIT=50
DB_TOP_N_PREDICTIONS=20
```

These can now be changed without modifying code.

### 8. Flask Application Updates

**Old application startup:**

```python
python application.py --host 0.0.0.0 --port 8002 --debug
```

**New application startup:**

```bash
# Environment variables control defaults
export SERVER_HOST=0.0.0.0
export SERVER_PORT=5000
export FLASK_DEBUG=true

python application.py

# Or still use command-line args
python application.py --host 0.0.0.0 --port 5000 --debug
```

### 9. Testing the Migration

1. **Start Neo4j:**

   ```bash
   docker-compose up -d neo4j
   ```

2. **Verify Neo4j is running:**
   - Open http://localhost:7474
   - Login with credentials from .env

3. **Start the application:**

   ```bash
   docker-compose up app
   ```

4. **Test endpoints:**

   ```bash
   # Health check
   curl http://localhost:5000/hello

   # API health
   curl http://localhost:5000/api/health
   ```

### 10. Dependency Updates

Key dependency version changes:

| Package      | Old Version | New Version        |
| ------------ | ----------- | ------------------ |
| Flask        | 1.1.2       | 3.0+               |
| neo4j        | 4.2.1       | 5.25+              |
| numpy        | 1.20.1      | 2.1+               |
| pandas       | 1.2.3       | 2.2+               |
| scikit-learn | 0.24.1      | 1.5+               |
| boto         | 2.49.0      | Removed (not used) |
| s3fs         | 0.6.0       | Removed (not used) |

**Added:**

- python-dotenv (for .env file support)

### 11. Rollback Plan

If you need to rollback to the old setup:

1. Keep the old `requirements.txt` file
2. Don't delete `mykeys.py`
3. Keep the `.elasticbeanstalk/` directory
4. Git tag before migration: `git tag pre-modernization`

To rollback:

```bash
git checkout pre-modernization
conda env create -n drug_server -f requirements.txt
python application.py
```

## Checklist

- [ ] Install uv package manager
- [ ] Create `.env` file from `.env.example`
- [ ] Migrate secrets from `mykeys.py` to `.env`
- [ ] Update directory paths in `.env` if needed
- [ ] Install dependencies with `uv pip install -e .`
- [ ] Test Neo4j connection
- [ ] Test application locally
- [ ] Build Docker image
- [ ] Test Docker container
- [ ] Deploy to production environment
- [ ] Update monitoring/logging configuration
- [ ] Update CI/CD pipelines
- [ ] Update documentation for team

## Troubleshooting

### "Module 'mykeys' not found"

This is expected! The new code doesn't use `mykeys.py`. Make sure your `.env` file has all required variables.

### Neo4j connection errors

Check:

1. Neo4j is running: `docker-compose ps neo4j`
2. Correct URI in `.env`: `NEO4J_URI=neo4j://localhost:7687`
3. Correct credentials in `.env`

### Import errors with updated packages

Some APIs changed between versions. Check:

- Flask 3.x migration guide
- Neo4j Python driver 5.x changelog
- NumPy 2.0 migration guide

## Support

For issues during migration:

1. Check error logs: `docker-compose logs app`
2. Verify environment variables: `docker-compose exec app env | grep NEO4J`
3. Test dependencies: `uv pip list`

## Next Steps After Migration

1. **Set up CI/CD** for Docker image builds
2. **Configure monitoring** (Prometheus, Grafana, etc.)
3. **Set up log aggregation** (ELK stack, CloudWatch, etc.)
4. **Implement health checks** in production
5. **Configure auto-scaling** based on your platform
6. **Set up automated backups** for Neo4j data
7. **Review security** (secrets management, network policies)
