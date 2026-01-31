# Getting Started with BIA Acquisition Agent

## Phase 1: Foundation Setup

This guide will help you set up the development environment for Phase 1 of the BIA Acquisition Agent project.

## Prerequisites

Before you begin, ensure you have the following installed:

1. **Python 3.11+**
   ```bash
   python --version  # Should be 3.11 or higher
   ```

2. **Node.js 18+** (for frontend in later phases)
   ```bash
   node --version  # Should be 18 or higher
   ```

3. **PostgreSQL 15**
   ```bash
   psql --version
   ```

4. **MongoDB** (local or MongoDB Atlas account)

5. **Redis**
   ```bash
   redis-cli --version
   ```

6. **Git**
   ```bash
   git --version
   ```

## Step 1: API Keys Setup

You'll need accounts and API keys for:

### 1. Anthropic Claude API
- Sign up at https://console.anthropic.com/
- Create an API key
- Copy the key (starts with `sk-ant-`)

### 2. Pinecone Vector Database
- Sign up at https://www.pinecone.io/
- Create a free account
- Create an API key
- Note your environment (e.g., `us-east-1-aws`)

### 3. AWS Account (Optional for Phase 1)
- Create AWS account at https://aws.amazon.com/
- Create IAM user with S3 access
- Generate access key and secret key

## Step 2: Environment Setup

1. **Clone/Navigate to Project**
   ```bash
   cd ~/bia-acquisition-agent
   ```

2. **Create Virtual Environment**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python Dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

   This will install all necessary packages including:
   - FastAPI
   - Anthropic SDK
   - LangChain
   - Pinecone client
   - Document processing libraries
   - Database drivers

4. **Configure Environment Variables**
   ```bash
   cd ..  # Back to project root
   cp .env.example .env
   ```

   Edit `.env` with your actual values:
   ```bash
   # Required
   ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
   PINECONE_API_KEY=your-pinecone-key
   PINECONE_ENVIRONMENT=us-east-1-aws

   # Database (update if using remote databases)
   DATABASE_URL=postgresql://bia_user:password@localhost:5432/bia_acquisitions
   MONGODB_URI=mongodb://localhost:27017/bia_acquisitions
   REDIS_URL=redis://localhost:6379/0

   # AWS (optional for Phase 1)
   AWS_ACCESS_KEY_ID=your-key
   AWS_SECRET_ACCESS_KEY=your-secret
   S3_BUCKET_NAME=bia-acquisition-documents-dev
   ```

## Step 3: Database Setup

### PostgreSQL

1. **Create Database**
   ```bash
   psql -U postgres
   ```

   In psql:
   ```sql
   CREATE DATABASE bia_acquisitions;
   CREATE USER bia_user WITH PASSWORD 'password';
   GRANT ALL PRIVILEGES ON DATABASE bia_acquisitions TO bia_user;
   \q
   ```

2. **Create Tables**
   The tables will be created automatically when you first run the FastAPI application.

### MongoDB

If using local MongoDB:
```bash
# Start MongoDB service
mongod --dbpath ~/data/db
```

If using MongoDB Atlas:
- Create a free cluster at https://www.mongodb.com/cloud/atlas
- Get connection string and update `MONGODB_URI` in `.env`

### Redis

```bash
# Start Redis server
redis-server
```

## Step 4: Initialize Pinecone Vector Database

The Pinecone index will be created automatically during document ingestion, but you can verify connection:

```python
from pinecone import Pinecone

pc = Pinecone(api_key="your-api-key")
print(pc.list_indexes())
```

## Step 5: Verify Installation

1. **Test Backend**
   ```bash
   cd backend
   source venv/bin/activate
   python -c "import fastapi; import anthropic; import pinecone; print('All imports successful!')"
   ```

2. **Start API Server**
   ```bash
   uvicorn src.api.main:app --reload
   ```

   You should see:
   ```
   INFO:     Uvicorn running on http://127.0.0.1:8000
   INFO:     Application startup complete.
   ```

3. **Test API Endpoints**
   Open browser to http://localhost:8000/docs

   You should see the FastAPI interactive documentation.

   Try the health check:
   - http://localhost:8000/health

## Step 6: Document Ingestion

Now you're ready to ingest the BIA documents!

### Option A: Test with Limited Files (Recommended First)

```bash
cd scripts
python ingest_documents.py --limit 10
```

This will:
- Copy first 10 documents from source
- Process and extract text
- Generate embeddings
- Store in vector database

### Option B: Full Ingestion (2,483 files - Takes 30-60 minutes)

```bash
python ingest_documents.py
```

This will process all BIA documents.

### Monitor Progress

The script shows a progress bar:
```
Processing documents: 100%|██████████| 2483/2483 [45:23<00:00,  1.09s/it]
```

### Verify Ingestion

After completion, check:

1. **MongoDB Collections**
   ```bash
   mongosh
   use bia_acquisitions
   db.processed_documents.countDocuments()
   db.document_chunks.countDocuments()
   ```

2. **Vector Store**
   ```bash
   curl http://localhost:8000/api/v1/analytics/vector-store-stats
   ```

## Step 7: Test RAG Retrieval

Create a test script `test_rag.py`:

```python
import sys
sys.path.append('backend')

from backend.src.knowledge.retrieval import rag_retriever

# Test query
results = rag_retriever.retrieve(
    query="How do I write a Statement of Work for occupational therapy?",
    top_k=3
)

for i, result in enumerate(results, 1):
    print(f"\n=== Result {i} ===")
    print(f"Score: {result['score']:.4f}")
    print(f"Source: {result['metadata']['file_path']}")
    print(f"Text: {result['text'][:200]}...")
```

Run:
```bash
python test_rag.py
```

## Step 8: Explore the API

With the server running, you can:

1. **Create an Acquisition**
   ```bash
   curl -X POST http://localhost:8000/api/v1/acquisitions/ \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Test Acquisition",
       "description": "Test description",
       "acquisition_type": "Simplified Acquisition",
       "estimated_value": 50000
     }'
   ```

2. **Query Knowledge Base**
   ```bash
   curl -X POST http://localhost:8000/api/v1/agents/query \
     -H "Content-Type: application/json" \
     -d '{
       "query": "Buy Indian Act requirements",
       "top_k": 3
     }'
   ```

3. **View Dashboard Stats**
   ```bash
   curl http://localhost:8000/api/v1/analytics/dashboard
   ```

## Common Issues & Solutions

### Issue: "Module not found" errors

**Solution**: Ensure virtual environment is activated and all dependencies installed:
```bash
source backend/venv/bin/activate
pip install -r backend/requirements.txt
```

### Issue: PostgreSQL connection refused

**Solution**: Ensure PostgreSQL is running:
```bash
# Check status
pg_ctl status

# Start if not running
pg_ctl start -D /usr/local/var/postgres
```

### Issue: Pinecone "Unauthorized" error

**Solution**: Verify API key in `.env` file is correct and has no extra spaces.

### Issue: MongoDB connection timeout

**Solution**:
- If local: Start MongoDB with `mongod --dbpath ~/data/db`
- If Atlas: Check connection string and network access in Atlas dashboard

### Issue: Out of memory during ingestion

**Solution**: Process in batches:
```bash
python ingest_documents.py --limit 500
# Wait for completion, then run again with skip-copy
python ingest_documents.py --skip-copy --limit 500
```

## Next Steps

After successful Phase 1 setup:

1. ✅ Document processing pipeline working
2. ✅ Vector database populated with BIA documents
3. ✅ RAG retrieval returning relevant results
4. ✅ API endpoints functional

**You're ready for Phase 2: Core Agents & Document Generation!**

Proceed to `docs/PHASE_2_GUIDE.md` for next steps.

## Getting Help

- Check logs: `tail -f logs/app.log`
- API documentation: http://localhost:8000/docs
- Pinecone dashboard: https://app.pinecone.io/
- MongoDB Compass: https://www.mongodb.com/products/compass

## Development Workflow

Typical development workflow:

```bash
# 1. Activate environment
cd backend
source venv/bin/activate

# 2. Start services (in separate terminals)
redis-server
mongod --dbpath ~/data/db

# 3. Start API
uvicorn src.api.main:app --reload

# 4. Make changes to code
# FastAPI will auto-reload

# 5. Test changes
curl http://localhost:8000/api/v1/...

# 6. Run tests
cd backend
pytest tests/ -v
```

## Project Structure Reminder

```
bia-acquisition-agent/
├── backend/
│   ├── src/
│   │   ├── knowledge/      # ✅ Phase 1 Complete
│   │   ├── api/            # ✅ Phase 1 Complete
│   │   ├── models/         # ✅ Phase 1 Complete
│   │   ├── agents/         # Phase 2
│   │   └── generation/     # Phase 2
│   └── tests/
├── data/
│   └── raw/BIA/           # Your 2,483 documents
├── scripts/
│   └── ingest_documents.py # ✅ Phase 1 Complete
└── docs/
```

Happy coding!
