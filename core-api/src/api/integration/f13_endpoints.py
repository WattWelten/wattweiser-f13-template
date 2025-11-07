"""
F13-OS API-Endpoints für KB-Artikel-Sync und RAG-Integration.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, List, Any, Optional
import logging
import sys
import os
import requests
from pathlib import Path

# Add parent directory to path for imports
# Im Container: /app/src/api/integration/f13_endpoints.py
# 4 Ebenen hoch = /app/ (dort ist src/integration verfügbar)
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.integration.f13_client import F13Client, search_kb_rag, sync_kb_article
from src.integration.f13_sync import sync_kb_to_f13, sync_top_kb_drafts
from src.integration.kb_status import get_tracker, approve_kb, sync_kb_to_f13_status

logger = logging.getLogger(__name__)

# F13-OS API Key (optional)
F13_API_KEY = os.getenv("F13_API_KEY", "")

router = APIRouter(prefix="/api/v1/f13", tags=["f13"])


@router.post("/search")
def f13_search_kb(payload: dict):
    """
    Suche KB-Artikel via F13 RAG-Microservice (semantische Suche).
    
    Request Body:
        - query: Suchanfrage (required)
        - limit: Maximale Anzahl Ergebnisse (optional, default: 5)
    
    Returns:
        Liste von KB-Artikel-Dicts mit confidence, title, content
    """
    query = payload.get("query", "")
    limit = payload.get("limit", 5)
    
    if not query:
        raise HTTPException(status_code=400, detail="Query field is required")
    
    try:
        results = search_kb_rag(query, limit=limit)
        return {
            "count": len(results),
            "query": query,
            "results": results
        }
    except Exception as e:
        logger.error(f"Error in F13 KB search: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync_kb")
def f13_sync_kb(payload: dict):
    """
    Sync KB-Artikel zu F13-OS.
    
    Request Body:
        - kb_draft: KB-Artikel-Dict mit title, content_md, metadata (optional)
        - dry_run: Nur simulieren, nicht wirklich syncen (optional, default: false)
    
    Returns:
        Sync-Result mit status, kb_id, f13_id
    """
    kb_draft = payload.get("kb_draft")
    dry_run = payload.get("dry_run", False)
    
    if not kb_draft:
        raise HTTPException(status_code=400, detail="kb_draft field is required")
    
    try:
        if dry_run:
            logger.info(f"DRY RUN: Would sync KB article '{kb_draft.get('kb_id', 'unknown')}'")
            return {
                "status": "dry_run",
                "kb_id": kb_draft.get('kb_id', 'unknown'),
                "message": "Dry run completed"
            }
        
        # Sync KB-Artikel (Status wird automatisch aktualisiert)
        result = sync_kb_article(kb_draft)
        
        # Prüfe ob Status als "synced" markiert werden sollte
        if result.get('status') == 'success' and result.get('f13_id'):
            try:
                sync_kb_to_f13_status(result.get('kb_id', ''), result.get('f13_id', ''))
            except Exception as e:
                logger.warning(f"Error updating KB status after sync: {e}")
        
        return result
    except Exception as e:
        logger.error(f"Error in F13 KB sync: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync_top")
def f13_sync_top_kb(payload: dict):
    """
    Sync Top-N KB-Drafts zu F13-OS.
    
    Request Body:
        - top_n: Anzahl der Top-KB-Drafts zu syncen (optional, default: 3)
        - dry_run: Nur simulieren (optional, default: false)
    
    Returns:
        Sync-Results mit stats
    """
    top_n = payload.get("top_n", 3)
    dry_run = payload.get("dry_run", False)
    
    try:
        results = sync_top_kb_drafts(top_n=top_n, dry_run=dry_run)
        return results
    except Exception as e:
        logger.error(f"Error in F13 top KB sync: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/kb_articles")
def f13_get_kb_articles(limit: Optional[int] = 10, status: Optional[str] = None):
    """
    Hole KB-Artikel aus F13-OS (Mock-Implementierung).
    
    Query Parameters:
        - limit: Maximale Anzahl Artikel (optional, default: 10)
        - status: Filter nach Status (draft, approved, synced) (optional)
    
    Returns:
        Liste von KB-Artikeln mit Status
    """
    # Mock-Implementierung - später durch echte F13-API ersetzen
    from pathlib import Path
    
    kb_dir = Path("kb_drafts")
    kb_articles = []
    tracker = get_tracker()
    
    if kb_dir.exists():
        kb_files = list(kb_dir.glob("KB-*.md"))
        
        # Filter nach Status falls angegeben
        if status:
            statuses = tracker.get_by_status(status)
            kb_files = [f for f in kb_files if f.stem in statuses]
        
        for kb_file in kb_files[:limit]:
            try:
                with open(kb_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                kb_id = kb_file.stem
                title = content.split('\n')[0].replace('#', '').strip()
                
                # Hole Status
                kb_status = tracker.get_status(kb_id)
                
                kb_articles.append({
                    "kb_id": kb_id,
                    "title": title,
                    "content": content[:500],
                    "status": kb_status.get("status", "draft"),
                    "approved_by": kb_status.get("approved_by"),
                    "synced_to_f13": kb_status.get("synced_to_f13", False),
                    "f13_id": kb_status.get("f13_id"),
                    "source": "f13_mock"
                })
            except Exception as e:
                logger.error(f"Error loading KB article {kb_file}: {e}")
    
    return {
        "count": len(kb_articles),
        "status_filter": status,
        "articles": kb_articles
    }


@router.post("/approve")
def f13_approve_kb(payload: dict):
    """
    Genehmige einen KB-Artikel (Human-in-the-Loop).
    
    Request Body:
        - kb_id: KB-Artikel-ID (required)
        - approved_by: Genehmiger (optional, default: "user")
    
    Returns:
        Status-Update-Result
    """
    kb_id = payload.get("kb_id")
    approved_by = payload.get("approved_by", "user")
    
    if not kb_id:
        raise HTTPException(status_code=400, detail="kb_id field is required")
    
    try:
        status = approve_kb(kb_id, approved_by)
        return {
            "status": "success",
            "kb_id": kb_id,
            "status_data": status,
            "message": f"KB article '{kb_id}' approved by {approved_by}"
        }
    except Exception as e:
        logger.error(f"Error approving KB article '{kb_id}': {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{kb_id}")
def f13_get_kb_status(kb_id: str):
    """
    Hole Status für einen KB-Artikel.
    
    Path Parameters:
        - kb_id: KB-Artikel-ID
    
    Returns:
        Status-Dict
    """
    try:
        tracker = get_tracker()
        status = tracker.get_status(kb_id)
        return {
            "kb_id": kb_id,
            "status": status
        }
    except Exception as e:
        logger.error(f"Error getting KB status for '{kb_id}': {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat")
def f13_chat(payload: dict):
    """
    Chat-Integration für Ticket-Lösungen via F13-OS.
    
    Request Body:
        - message: Chat-Nachricht (required)
        - chat_history: Chat-Verlauf (optional, default: [])
        - language_model: LLM-Modell (optional, default: aus Config)
        - ticket_context: Ticket-Kontext für bessere Antworten (optional)
    
    Returns:
        Chat-Response mit content und reason
    """
    message = payload.get("message", "")
    chat_history = payload.get("chat_history", [])
    language_model = payload.get("language_model", "gpt-4o-mini")
    ticket_context = payload.get("ticket_context", "")
    
    if not message:
        raise HTTPException(status_code=400, detail="message field is required")
    
    try:
        from src.integration.f13_client import F13Client
        import time
        
        client = F13Client()
        
        # Wenn Mock-Mode: Fallback auf lokale Suche
        if client.use_mock:
            # Mock-Chat: Nutze RAG-Suche als Fallback
            results = client.search_kb_rag(message, limit=3)
            if results:
                content = f"Basierend auf der Knowledge Base:\n\n"
                for idx, result in enumerate(results, 1):
                    content += f"{idx}. {result.get('title', 'Unbekannt')}\n"
                    content += f"   {result.get('content', '')[:200]}...\n\n"
                content += "\nBitte prüfen Sie die Knowledge Base für detaillierte Anleitungen."
            else:
                content = "Keine passenden Lösungen in der Knowledge Base gefunden. Bitte kontaktieren Sie den IT-Support."
            
            return {
                "content": content,
                "reason": "Mock-Mode: RAG-Suche verwendet",
                "source": "f13_mock"
            }
        
        # Echte F13-OS Chat API-Call
        f13_api_url = client.api_url
        chat_endpoint = f"{f13_api_url}/chat/completion"
        
        # Transformiere Chat-History zu F13-Format
        f13_chat_history = []
        for msg in chat_history:
            f13_chat_history.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        # System-Message mit Ticket-Kontext
        system_message = "Du bist ein hilfreicher IT-Support-Assistent für die Stadt Osnabrück."
        if ticket_context:
            system_message += f"\n\nTicket-Kontext: {ticket_context}"
        
        f13_chat_history.append({
            "role": "system",
            "content": system_message
        })
        
        # Neue Nachricht
        f13_chat_history.append({
            "role": "user",
            "content": message
        })
        
        # F13-OS Chat Request
        f13_payload = {
            "new_message": {
                "role": "user",
                "content": message
            },
            "chat_history": f13_chat_history[:-1],  # Ohne neue Nachricht
            "language_model": language_model,
            "request_timestamp": int(time.time())
        }
        
        headers = {"Content-Type": "application/json"}
        if F13_API_KEY:
            headers["Authorization"] = f"Bearer {F13_API_KEY}"
        
        response = requests.post(
            chat_endpoint,
            json=f13_payload,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        return {
            "content": result.get("content", ""),
            "reason": result.get("reason"),
            "source": "f13_chat"
        }
        
    except requests.exceptions.Timeout:
        logger.error(f"F13 Chat API timeout: {chat_endpoint}")
        raise HTTPException(status_code=504, detail="F13 Chat API timeout")
    except requests.exceptions.ConnectionError:
        logger.error(f"F13 Chat API connection error: {chat_endpoint}")
        # Fallback auf Mock
        results = client.search_kb_rag(message, limit=3)
        if results:
            content = f"F13-OS nicht erreichbar. Basierend auf lokaler Knowledge Base:\n\n"
            for idx, result in enumerate(results, 1):
                content += f"{idx}. {result.get('title', 'Unbekannt')}\n"
                content += f"   {result.get('content', '')[:200]}...\n\n"
        else:
            content = "F13-OS nicht erreichbar und keine lokalen Lösungen gefunden."
        
        return {
            "content": content,
            "reason": "F13-OS nicht erreichbar, Fallback auf lokale Suche",
            "source": "fallback"
        }
    except Exception as e:
        logger.error(f"Error in F13 Chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


    except Exception as e:
        logger.error(f"Error getting KB status for '{kb_id}': {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat")
def f13_chat(payload: dict):
    """
    Chat-Integration für Ticket-Lösungen via F13-OS.
    
    Request Body:
        - message: Chat-Nachricht (required)
        - chat_history: Chat-Verlauf (optional, default: [])
        - language_model: LLM-Modell (optional, default: aus Config)
        - ticket_context: Ticket-Kontext für bessere Antworten (optional)
    
    Returns:
        Chat-Response mit content und reason
    """
    message = payload.get("message", "")
    chat_history = payload.get("chat_history", [])
    language_model = payload.get("language_model", "gpt-4o-mini")
    ticket_context = payload.get("ticket_context", "")
    
    if not message:
        raise HTTPException(status_code=400, detail="message field is required")
    
    try:
        from src.integration.f13_client import F13Client
        import time
        
        client = F13Client()
        
        # Wenn Mock-Mode: Fallback auf lokale Suche
        if client.use_mock:
            # Mock-Chat: Nutze RAG-Suche als Fallback
            results = client.search_kb_rag(message, limit=3)
            if results:
                content = f"Basierend auf der Knowledge Base:\n\n"
                for idx, result in enumerate(results, 1):
                    content += f"{idx}. {result.get('title', 'Unbekannt')}\n"
                    content += f"   {result.get('content', '')[:200]}...\n\n"
                content += "\nBitte prüfen Sie die Knowledge Base für detaillierte Anleitungen."
            else:
                content = "Keine passenden Lösungen in der Knowledge Base gefunden. Bitte kontaktieren Sie den IT-Support."
            
            return {
                "content": content,
                "reason": "Mock-Mode: RAG-Suche verwendet",
                "source": "f13_mock"
            }
        
        # Echte F13-OS Chat API-Call
        f13_api_url = client.api_url
        chat_endpoint = f"{f13_api_url}/chat/completion"
        
        # Transformiere Chat-History zu F13-Format
        f13_chat_history = []
        for msg in chat_history:
            f13_chat_history.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        # System-Message mit Ticket-Kontext
        system_message = "Du bist ein hilfreicher IT-Support-Assistent für die Stadt Osnabrück."
        if ticket_context:
            system_message += f"\n\nTicket-Kontext: {ticket_context}"
        
        f13_chat_history.append({
            "role": "system",
            "content": system_message
        })
        
        # Neue Nachricht
        f13_chat_history.append({
            "role": "user",
            "content": message
        })
        
        # F13-OS Chat Request
        f13_payload = {
            "new_message": {
                "role": "user",
                "content": message
            },
            "chat_history": f13_chat_history[:-1],  # Ohne neue Nachricht
            "language_model": language_model,
            "request_timestamp": int(time.time())
        }
        
        headers = {"Content-Type": "application/json"}
        if F13_API_KEY:
            headers["Authorization"] = f"Bearer {F13_API_KEY}"
        
        response = requests.post(
            chat_endpoint,
            json=f13_payload,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        return {
            "content": result.get("content", ""),
            "reason": result.get("reason"),
            "source": "f13_chat"
        }
        
    except requests.exceptions.Timeout:
        logger.error(f"F13 Chat API timeout: {chat_endpoint}")
        raise HTTPException(status_code=504, detail="F13 Chat API timeout")
    except requests.exceptions.ConnectionError:
        logger.error(f"F13 Chat API connection error: {chat_endpoint}")
        # Fallback auf Mock
        results = client.search_kb_rag(message, limit=3)
        if results:
            content = f"F13-OS nicht erreichbar. Basierend auf lokaler Knowledge Base:\n\n"
            for idx, result in enumerate(results, 1):
                content += f"{idx}. {result.get('title', 'Unbekannt')}\n"
                content += f"   {result.get('content', '')[:200]}...\n\n"
        else:
            content = "F13-OS nicht erreichbar und keine lokalen Lösungen gefunden."
        
        return {
            "content": content,
            "reason": "F13-OS nicht erreichbar, Fallback auf lokale Suche",
            "source": "fallback"
        }
    except Exception as e:
        logger.error(f"Error in F13 Chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

