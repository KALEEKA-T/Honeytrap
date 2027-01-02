# HONEYTRAP Local Development Setup

## Requirements
- Python 3.11 or newer
- Git

Docker is not yet required for the initial in-memory vertical slice.

## Setup

```bash
git clone https://github.com/KALEEKA-T/Honeytrap.git
cd Honeytrap
git checkout rebuild/2027-baseline
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

Install dependencies and run tests:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

Start the research API:

```bash
uvicorn honeytrap.api:app --reload
```

Open the interactive API documentation at `http://127.0.0.1:8000/docs`. The current API uses in-memory state for local prototyping; it is not a production deployment and data is lost when the process restarts.

See the root README and architecture document for scope and safety boundaries.
