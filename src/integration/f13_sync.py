"""
F13-OS KB-Artikel-Sync-Logik.
- Sync KB-Drafts zu F13-OS (Mock-Implementierung)
- Struktur vorbereitet für echte F13-OS API
"""
import logging
from pathlib import Path
from typing import List, Dict, Any
import json

from .f13_client import F13Client

logger = logging.getLogger(__name__)


def sync_kb_to_f13(kb_drafts: List[Dict[str, Any]], dry_run: bool = False) -> Dict[str, Any]:
    """
    Sync mehrere KB-Artikel zu F13-OS.
    
    Args:
        kb_drafts: Liste von KB-Artikel-Dicts
        dry_run: Nur simulieren, nicht wirklich syncen
    
    Returns:
        Sync-Result mit stats
    """
    client = F13Client()
    
    results = {
        "total": len(kb_drafts),
        "synced": 0,
        "failed": 0,
        "skipped": 0,
        "results": []
    }
    
    for kb_draft in kb_drafts:
        try:
            if dry_run:
                logger.info(f"DRY RUN: Would sync KB article '{kb_draft.get('kb_id', 'unknown')}'")
                results["skipped"] += 1
                results["results"].append({
                    "kb_id": kb_draft.get('kb_id', 'unknown'),
                    "status": "skipped",
                    "reason": "dry_run"
                })
            else:
                sync_result = client.sync_kb_article(kb_draft)
                if sync_result.get('status') == 'success':
                    results["synced"] += 1
                else:
                    results["failed"] += 1
                
                results["results"].append(sync_result)
                
        except Exception as e:
            logger.error(f"Error syncing KB article '{kb_draft.get('kb_id', 'unknown')}': {e}")
            results["failed"] += 1
            results["results"].append({
                "kb_id": kb_draft.get('kb_id', 'unknown'),
                "status": "error",
                "error": str(e)
            })
    
    logger.info(f"KB sync completed: {results['synced']} synced, {results['failed']} failed, {results['skipped']} skipped")
    return results


def sync_top_kb_drafts(top_n: int = 3, dry_run: bool = False) -> Dict[str, Any]:
    """
    Sync Top-N KB-Drafts zu F13-OS.
    
    Args:
        top_n: Anzahl der Top-KB-Drafts zu syncen
        dry_run: Nur simulieren
    
    Returns:
        Sync-Result
    """
    # Lade KB-Drafts aus Dateien
    from pathlib import Path
    kb_dir = Path("kb_drafts")
    
    kb_drafts = []
    if kb_dir.exists():
        for kb_file in list(kb_dir.glob("KB-*.md"))[:top_n]:
            try:
                with open(kb_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                kb_id = kb_file.stem
                title = content.split('\n')[0].replace('#', '').strip()
                kb_drafts.append({
                    'kb_id': kb_id,
                    'title': title,
                    'content_md': content,
                    'metadata': {}
                })
            except Exception as e:
                logger.error(f"Error loading KB draft {kb_file}: {e}")
    
    if not kb_drafts:
        logger.warning("No KB drafts found to sync")
        return {
            "total": 0,
            "synced": 0,
            "failed": 0,
            "skipped": 0,
            "results": []
        }
    
    # Nimm Top-N
    top_drafts = kb_drafts[:top_n]
    
    logger.info(f"Syncing top {len(top_drafts)} KB drafts to F13-OS...")
    return sync_kb_to_f13(top_drafts, dry_run=dry_run)

