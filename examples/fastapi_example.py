"""
Beispiel: F13-OS Integration in FastAPI
"""

from fastapi import FastAPI
import sys
from pathlib import Path

# Python-Path anpassen (falls als Submodule)
sys.path.insert(0, str(Path(__file__).parent.parent.absolute()))

# F13-Integration importieren
try:
    from core_api.src.api.integration.f13_endpoints import f13_router
except ImportError:
    # Fallback: Direkter Import
    from src.integration.f13_client import F13Client, search_kb_rag, sync_kb_article
    f13_router = None

app = FastAPI(title="F13-OS Integration Example")

# F13-Router einbinden (falls verfügbar)
if f13_router:
    app.include_router(f13_router)
    print("✅ F13-OS API-Endpoints eingebunden")
else:
    print("⚠️ F13-Router nicht verfügbar, verwende direkte Client-Calls")

@app.get("/")
async def root():
    """Root Endpoint"""
    return {
        "message": "F13-OS Integration Example",
        "f13_endpoints": f13_router is not None
    }

@app.get("/example/search")
async def example_search(query: str = "Passwort"):
    """Beispiel: KB-Suche"""
    try:
        results = search_kb_rag(query, limit=5)
        return {
            "query": query,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        return {"error": str(e)}

@app.post("/example/sync")
async def example_sync(kb_draft: dict):
    """Beispiel: KB-Artikel syncen"""
    try:
        result = sync_kb_article(kb_draft)
        return result
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

