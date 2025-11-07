# WattWeiser F13-OS Integration Template

**Wiederverwendbare F13-OS Integration für Python-Projekte**

Dieses Template bietet eine vollständige F13-OS Integration, die einfach in neue Projekte eingebunden werden kann. Die Integration wird automatisch vom Source-Repository (`osna-tickets`) synchronisiert.

## 🚀 Features

- **F13-OS API-Client** - Vollständiger Client für F13-OS API-Calls
- **KB-Artikel-Sync** - Automatische Synchronisation von KB-Artikeln zu F13-OS
- **RAG-Suche** - Semantische Suche in der Knowledge Base
- **Status-Tracking** - Human-in-the-Loop Workflow für KB-Artikel
- **FastAPI-Endpoints** - Vorgefertigte API-Endpoints für FastAPI
- **Mock-Mode** - Fallback-Modus für Entwicklung und Testing
- **Auto-Sync** - Automatische Updates vom Source-Repository

## 📦 Installation

### Option 1: Git Submodule (Empfohlen)

```bash
git submodule add https://github.com/WattWelten/wattweiser-f13-template.git f13-integration
```

### Option 2: Direkt kopieren

```bash
git clone https://github.com/WattWelten/wattweiser-f13-template.git
# Dateien in dein Projekt kopieren
```

### Option 3: Als Package (geplant)

```bash
pip install wattweiser-f13-integration
```

## 🔧 Integration

### FastAPI

```python
from fastapi import FastAPI
from core_api.src.api.integration.f13_endpoints import f13_router

app = FastAPI()
app.include_router(f13_router)
```

### Direkte Verwendung

```python
from src.integration.f13_client import F13Client, search_kb_rag, sync_kb_article

# KB-Suche
results = search_kb_rag("Passwort zurücksetzen", limit=5)

# KB-Artikel syncen
result = sync_kb_article({
    "kb_id": "KB-001",
    "title": "Passwort zurücksetzen",
    "content_md": "# Passwort zurücksetzen\n\n..."
})
```

## ⚙️ Konfiguration

### Environment Variables

```bash
# F13-OS API URL
F13_API_URL=https://f13-core.example.com

# RAG Endpoint
F13_RAG_ENDPOINT=/rag/query

# Mock-Mode (true/false)
F13_USE_MOCK=false

# API Key (optional)
F13_API_KEY=your-api-key
```

## 📚 API-Endpoints

### FastAPI Router

Wenn der `f13_router` eingebunden ist, stehen folgende Endpoints zur Verfügung:

- `POST /api/v1/f13/search` - KB-Suche via RAG
- `POST /api/v1/f13/sync_kb` - KB-Artikel syncen
- `POST /api/v1/f13/sync_top` - Top-N KB-Drafts syncen
- `GET /api/v1/f13/kb_articles` - KB-Artikel auflisten
- `POST /api/v1/f13/approve` - KB-Artikel freigeben
- `GET /api/v1/f13/status/{kb_id}` - KB-Status abrufen
- `POST /api/v1/f13/chat` - Chat-Integration

## 🔄 Auto-Sync

Dieses Repository wird automatisch vom Source-Repository (`osna-tickets`) synchronisiert:

- **Webhook-Trigger**: Sofort bei Änderungen an F13-Dateien
- **Scheduled Sync**: Täglich um 2 Uhr morgens (Fallback)
- **Manuell**: Via GitHub Actions UI auslösbar

### Sync-Status prüfen

```bash
# Letzte Sync-Commits anzeigen
git log --oneline --grep="Auto-sync"

# Sync manuell auslösen
gh workflow run auto-sync.yml
```

## 📖 Dokumentation

- **SETUP.md** - Detaillierte Setup-Anleitung
- **API.md** - API-Dokumentation
- **EXAMPLES.md** - Code-Beispiele

## 🤝 Verwendung in Projekten

### Schritt 1: Integration hinzufügen

```bash
git submodule add https://github.com/WattWelten/wattweiser-f13-template.git f13-integration
```

### Schritt 2: Code anpassen

```python
# Import-Pfade anpassen
from f13_integration.src.integration.f13_client import F13Client
```

### Schritt 3: Environment Variables setzen

```bash
export F13_API_URL=https://f13-core.example.com
export F13_USE_MOCK=false
```

## 🔍 Troubleshooting

### Problem: Import-Fehler

**Lösung:** Prüfe Python-Path und Import-Pfade

```python
import sys
sys.path.insert(0, 'f13-integration')
```

### Problem: Mock-Mode aktiv

**Lösung:** Environment Variable setzen

```bash
export F13_USE_MOCK=false
```

### Problem: Auto-Sync funktioniert nicht

**Lösung:** Prüfe GitHub Actions Logs und Webhook-Konfiguration

## 📝 Changelog

Alle Änderungen werden automatisch vom Source-Repository synchronisiert. Siehe Commit-Historie für Details.

## 🔗 Links

- **Source-Repository**: https://github.com/WattWelten/osna-tickets
- **F13-OS Dokumentation**: https://f13-os.de
- **Issues**: https://github.com/WattWelten/wattweiser-f13-template/issues

## 📄 Lizenz

Siehe Source-Repository für Lizenzinformationen.

---

**Letzte Aktualisierung:** Automatisch synchronisiert vom Source-Repository

