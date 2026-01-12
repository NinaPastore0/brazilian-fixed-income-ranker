# brazilian-fixed-income-ranker
A scalable system for ranking Brazilian fixed income funds by customer profile
## 🤖 Automation

### Weekly Automated Runs

The complete pipeline can run automatically with a single command:
```bash
python scripts/run_weekly.py
```

**This script:**
1. 📥 Downloads latest 12 months of CVM data
2. 🔄 Converts to pipeline format
3. 🧹 Cleans and validates data
4. 📊 Calculates features and scores
5. 🎯 Generates Top 5 rankings

**Duration:** ~15-20 minutes for 20,000+ funds

---

### Scheduling Options

#### Option 1: GitHub Actions (Recommended - Cloud-Based)

Runs automatically every Monday at 9 AM UTC.

**Setup:**
1. Workflow file already included: `.github/workflows/weekly_ranking.yml`
2. Push to GitHub - it will run automatically
3. View results in the "Actions" tab on GitHub

**Advantages:**
- ✅ No server needed
- ✅ Completely free
- ✅ Cloud-based
- ✅ Can trigger manually from GitHub website

---

#### Option 2: Cron Job (Server-Based)

For running on your own Linux/Mac server:
```bash
# Edit crontab
crontab -e

# Add this line (runs every Monday at 9 AM):
0 9 * * 1 cd /path/to/brazilian-fixed-income-ranker && python scripts/run_weekly.py
```

---

#### Option 3: Manual Execution

Run anytime with:
```bash
python scripts/run_weekly.py
```

---

### Automation Components

| Script | Purpose | Runtime |
|--------|---------|---------|
| `download_cvm_data.py` | Downloads 12 months of CVM files | 2-5 min |
| `load_cvm_data.py` | Converts CVM format to pipeline format | 1-2 min |
| `run_weekly.py` | Master script (runs all steps) | 15-20 min |

---

### Production Deployment

For enterprise deployment:

**AWS Lambda + EventBridge:**
```python
# Lambda function triggered by EventBridge schedule
def lambda_handler(event, context):
    subprocess.run(['python', 'scripts/run_weekly.py'])
```

**Docker Container:**
```dockerfile
FROM python:3.12
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["python", "scripts/run_weekly.py"]
```