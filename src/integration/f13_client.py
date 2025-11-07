"""
F13-OS API-Client für KB-Artikel-Sync und RAG-Integration.
- Mock-Integration für MVP/Hackathon
- Struktur vorbereitet für echte F13-OS API
"""
import os
import requests
import logging
from typing import Optional, Dict, List, Any
from pathlib import Path
import json
from datetime import datetime

logger = logging.getLogger(__name__)

# F13-OS Konfiguration
F13_API_URL = os.getenv("F13_API_URL", "http://localhost:9999")
F13_RAG_ENDPOINT = os.getenv("F13_RAG_ENDPOINT", "/rag/query")
F13_USE_MOCK = os.getenv("F13_USE_MOCK", "true").lower() == "true"
F13_API_KEY = os.getenv("F13_API_KEY", "")

# Mock-Data Storage
MOCK_DATA_DIR = Path("artifacts/f13_mock")
MOCK_DATA_DIR.mkdir(parents=True, exist_ok=True)


class F13Client:
    """F13-OS API-Client für KB-Artikel-Sync und RAG-Integration."""
    
    def __init__(self, api_url: str = None, use_mock: bool = None):
        """
        Initialisiere F13-Client.
        
        Args:
            api_url: F13-OS API URL (optional, nutzt Environment Variable)
            use_mock: Mock-Mode aktivieren (optional, nutzt Environment Variable)
        """
        self.api_url = api_url or F13_API_URL
        self.use_mock = use_mock if use_mock is not None else F13_USE_MOCK
        self.rag_endpoint = f"{self.api_url}{F13_RAG_ENDPOINT}"
        
        logger.info(f"F13-Client initialized: api_url={self.api_url}, use_mock={self.use_mock}")
    
    def search_kb_rag(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Suche KB-Artikel via F13 RAG-Microservice (semantische Suche).
        
        Args:
            query: Suchanfrage
            limit: Maximale Anzahl Ergebnisse
        
        Returns:
            Liste von KB-Artikel-Dicts mit confidence, title, content
        """
        if self.use_mock:
            return self._mock_search_kb(query, limit)
        
        try:
            # Echte F13 RAG API-Call
            headers = {}
            if F13_API_KEY:
                headers["Authorization"] = f"Bearer {F13_API_KEY}"
            
            response = requests.post(
                self.rag_endpoint,
                json={"query": query, "limit": limit},
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            
            result = response.json()
            # Transformiere F13-Response zu Standard-Format
            return self._transform_rag_response(result)
            
        except requests.exceptions.RequestException as e:
            logger.warning(f"F13 RAG API not available: {e}, falling back to mock")
            return self._mock_search_kb(query, limit)
    
    def _mock_search_kb(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Mock-Implementierung für KB-Suche."""
        # Lade KB-Drafts lokal (als Mock)
        # Fallback auf lokale Dateien wenn API nicht verfügbar
        from pathlib import Path
        kb_dir = Path("kb_drafts")
        
        # Lade KB-Drafts aus Dateien (Mock)
        kb_drafts = []
        if kb_dir.exists():
            for kb_file in list(kb_dir.glob("KB-*.md"))[:10]:
                try:
                    with open(kb_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    kb_id = kb_file.stem
                    title = content.split('\n')[0].replace('#', '').strip()
                    kb_drafts.append({
                        'kb_id': kb_id,
                        'title': title,
                        'content_md': content
                    })
                except Exception as e:
                    logger.error(f"Error loading KB draft {kb_file}: {e}")
        
        # Einfache Keyword-Suche (Mock)
        query_lower = query.lower()
        results = []
        
        for draft in kb_drafts[:limit]:
            title_lower = draft.get('title', '').lower()
            content_lower = draft.get('content_md', '').lower()
            
            score = 0.0
            if query_lower in title_lower:
                score += 0.8
            if query_lower in content_lower:
                score += 0.5
            
            if score > 0:
                results.append({
                    "kb_id": draft.get('kb_id', ''),
                    "title": draft.get('title', ''),
                    "content": draft.get('content_md', '')[:500],
                    "confidence": min(score, 1.0),
                    "source": "f13_mock",
                    "method": "keyword"
                })
        
        # Sortiere nach Confidence
        results_sorted = sorted(results, key=lambda x: x['confidence'], reverse=True)[:limit]
        
        logger.info(f"Mock KB search for '{query}': {len(results_sorted)} results")
        return results_sorted
    
    def _transform_rag_response(self, response: Dict) -> List[Dict[str, Any]]:
        """
        Transformiere F13 RAG-Response zu Standard-Format.
        
        Unterstützt verschiedene F13-OS Response-Formate:
        - F13-OS Core Mock: {"results": [{"id": ..., "title": ..., "content": ..., "score": ...}]}
        - F13-OS RAG Service: {"results": [{"id": ..., "title": ..., "content": ..., "score": ...}]}
        - Direkte Liste: [{"id": ..., "title": ..., "content": ..., "score": ...}]
        """
        results = []
        
        if isinstance(response, list):
            # Direkte Liste von Ergebnissen
            for item in response:
                results.append({
                    "kb_id": item.get('id', item.get('kb_id', '')),
                    "title": item.get('title', ''),
                    "content": item.get('content', item.get('content_md', '')),
                    "confidence": item.get('score', item.get('confidence', 0.0)),
                    "source": "f13_rag",
                    "method": "semantic"
                })
        elif isinstance(response, dict):
            # Dict mit 'results' Key
            items = response.get('results', response.get('data', []))
            for item in items:
                results.append({
                    "kb_id": item.get('id', item.get('kb_id', '')),
                    "title": item.get('title', ''),
                    "content": item.get('content', item.get('content_md', '')),
                    "confidence": item.get('score', item.get('confidence', 0.0)),
                    "source": "f13_rag",
                    "method": "semantic"
                })
        
        return results
    
    def sync_kb_article(self, kb_draft: Dict[str, Any], update_status: bool = True) -> Dict[str, Any]:
        """
        Sync KB-Artikel zu F13-OS (Mock-Implementierung).
        
        Args:
            kb_draft: KB-Artikel-Dict mit title, content, metadata
            update_status: Status im Tracker aktualisieren (optional, default: True)
        
        Returns:
            Sync-Result mit status, kb_id, f13_id
        """
        if self.use_mock:
            sync_result = self._mock_sync_kb(kb_draft)
        else:
            try:
                # Echte F13 Core API-Call
                # POST /api/v1/kb/articles
                headers = {"Content-Type": "application/json"}
                if F13_API_KEY:
                    headers["Authorization"] = f"Bearer {F13_API_KEY}"
                
                # Transformiere KB-Draft zu F13-OS Format
                f13_payload = {
                    "title": kb_draft.get('title', ''),
                    "content": kb_draft.get('content_md', kb_draft.get('content', '')),
                    "metadata": kb_draft.get('metadata', {}),
                    "kb_id": kb_draft.get('kb_id', '')
                }
                
                response = requests.post(
                    f"{self.api_url}/api/v1/kb/articles",
                    json=f13_payload,
                    headers=headers,
                    timeout=30
                )
                response.raise_for_status()
                
                result = response.json()
                sync_result = {
                    "status": "success",
                    "kb_id": kb_draft.get('kb_id', ''),
                    "f13_id": result.get('id', result.get('f13_id', '')),
                    "timestamp": result.get('timestamp', result.get('created_at', datetime.now().isoformat())),
                    "source": "f13_api"
                }
                
                logger.info(f"KB article '{kb_draft.get('kb_id', 'unknown')}' synced to F13-OS: {sync_result.get('f13_id')}")
                
            except requests.exceptions.Timeout:
                logger.error(f"F13 API timeout: {self.api_url}")
                sync_result = {
                    "status": "error",
                    "kb_id": kb_draft.get('kb_id', ''),
                    "error": "F13 API timeout",
                    "source": "f13_api"
                }
            except requests.exceptions.ConnectionError:
                logger.error(f"F13 API connection error: {self.api_url}")
                sync_result = {
                    "status": "error",
                    "kb_id": kb_draft.get('kb_id', ''),
                    "error": "F13 API connection error",
                    "source": "f13_api"
                }
            except requests.exceptions.HTTPError as e:
                logger.error(f"F13 API HTTP error: {e.response.status_code} - {e.response.text}")
                sync_result = {
                    "status": "error",
                    "kb_id": kb_draft.get('kb_id', ''),
                    "error": f"F13 API HTTP error: {e.response.status_code}",
                    "source": "f13_api"
                }
            except Exception as e:
                logger.error(f"F13 API error: {e}")
                sync_result = {
                    "status": "error",
                    "kb_id": kb_draft.get('kb_id', ''),
                    "error": str(e),
                    "source": "f13_api"
                }
        
        # Update Status-Tracker
        if update_status and sync_result.get('status') == 'success':
            try:
                from .kb_status import sync_kb_to_f13_status
                sync_kb_to_f13_status(
                    sync_result.get('kb_id', ''),
                    sync_result.get('f13_id', '')
                )
            except Exception as e:
                logger.warning(f"Error updating KB status: {e}")
        
        return sync_result
    
    def _mock_sync_kb(self, kb_draft: Dict[str, Any]) -> Dict[str, Any]:
        """Mock-Implementierung für KB-Sync."""
        # Speichere lokal (Mock-Sync)
        kb_id = kb_draft.get('kb_id', 'unknown')
        sync_file = MOCK_DATA_DIR / f"f13_sync_{kb_id}.json"
        
        sync_data = {
            "kb_id": kb_id,
            "title": kb_draft.get('title', ''),
            "content": kb_draft.get('content_md', ''),
            "metadata": kb_draft.get('metadata', {}),
            "status": "synced",
            "timestamp": datetime.now().isoformat(),
            "source": "f13_mock"
        }
        
        with open(sync_file, 'w', encoding='utf-8') as f:
            json.dump(sync_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Mock KB sync for '{kb_id}': saved to {sync_file}")
        
        return {
            "status": "success",
            "kb_id": kb_id,
            "f13_id": f"f13_mock_{kb_id}",
            "timestamp": sync_data["timestamp"],
            "source": "f13_mock"
        }


# Convenience Functions
def search_kb_rag(query: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Suche KB-Artikel via F13 RAG (Convenience Function)."""
    client = F13Client()
    return client.search_kb_rag(query, limit)


def sync_kb_article(kb_draft: Dict[str, Any]) -> Dict[str, Any]:
    """Sync KB-Artikel zu F13-OS (Convenience Function)."""
    client = F13Client()
    return client.sync_kb_article(kb_draft)

