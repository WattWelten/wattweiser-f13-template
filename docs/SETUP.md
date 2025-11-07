# F13-OS Integration Setup

**Schritt-für-Schritt Anleitung zur Integration von F13-OS in dein Projekt**

## Voraussetzungen

- Python 3.11+
- FastAPI (optional, für API-Endpoints)
- F13-OS Service (optional, Mock-Mode verfügbar)

## Installation

### Schritt 1: Repository hinzufügen

**Option A: Git Submodule (Empfohlen)**

```bash
git submodule add https://github.com/WattWelten/wattweiser-f13-template.git f13-integration
git submodule update --init --recursive
```

**Option B: Direkt kopieren**

```bash
git clone https://github.com/WattWelten/wattweiser-f13-template.git
# Dateien in dein Projekt kopieren
```

### Schritt 2: Dependencies installieren

```bash
pip install requests fastapi
```

### Schritt 3: Code integrieren

**FastAPI:**

```python
from fastapi import FastAPI
import sys
from pathlib import Path

# Python-Path anpassen
sys.path.insert(0, str(Path("f13-integration").absolute()))

from core_api.src.api.integration.f13_endpoints import f13_router

app = FastAPI()
app.include_router(f13_router)
```

**Direkte Verwendung:**

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path("f13-integration").absolute()))

from src.integration.f13_client import F13Client

client = F13Client()
results = client.search_kb_rag("Passwort zurücksetzen")
```

## Konfiguration

### Environment Variables

```bash
# F13-OS API URL
export F13_API_URL=https://f13-core.example.com

# RAG Endpoint
export F13_RAG_ENDPOINT=/rag/query

# Mock-Mode deaktivieren
export F13_USE_MOCK=false

# API Key (optional)
export F13_API_KEY=your-api-key
```

### Docker

```dockerfile
ENV F13_API_URL=https://f13-core.example.com
ENV F13_USE_MOCK=false
```

## Verwendung

### KB-Suche

```python
from src.integration.f13_client import search_kb_rag

results = search_kb_rag("Passwort zurücksetzen", limit=5)
for result in results:
    print(f"{result['title']}: {result['confidence']}")
```

### KB-Artikel syncen

```python
from src.integration.f13_client import sync_kb_article

result = sync_kb_article({
    "kb_id": "KB-001",
    "title": "Passwort zurücksetzen",
    "content_md": "# Passwort zurücksetzen\n\n...",
    "metadata": {}
})

if result['status'] == 'success':
    print(f"Synced: {result['f13_id']}")
```

### Status-Tracking

```python
from src.integration.kb_status import approve_kb, sync_kb_to_f13_status

# KB-Artikel freigeben
approve_kb("KB-001", approved_by="admin")

# Status nach Sync aktualisieren
sync_kb_to_f13_status("KB-001", "f13-123")
```

## Troubleshooting

### Import-Fehler

**Problem:** `ModuleNotFoundError: No module named 'src.integration'`

**Lösung:** Python-Path anpassen

```python
import sys
sys.path.insert(0, 'f13-integration')
```

### Mock-Mode aktiv

**Problem:** Immer Mock-Responses

**Lösung:** Environment Variable setzen

```bash
export F13_USE_MOCK=false
```

### F13-OS nicht erreichbar

**Problem:** Connection Errors

**Lösung:** 
1. Prüfe `F13_API_URL`
2. Prüfe Netzwerk-Verbindung
3. Mock-Mode als Fallback nutzen

---

**Letzte Aktualisierung:** Automatisch synchronisiert

