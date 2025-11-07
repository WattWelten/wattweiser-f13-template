"""
KB-Artikel-Status-Tracking für Human-in-the-Loop Workflow.
- Speichert Status für jeden KB-Artikel (draft, approved, synced)
- Ermöglicht Status-Updates und Abfragen
"""
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

# Status-Tracking-Datei
STATUS_DIR = Path("artifacts/kb_status")
STATUS_DIR.mkdir(parents=True, exist_ok=True)
STATUS_FILE = STATUS_DIR / "kb_status.json"


class KBStatusTracker:
    """Tracker für KB-Artikel-Status (draft, approved, synced)."""
    
    def __init__(self, status_file: Path = None):
        """
        Initialisiere Status-Tracker.
        
        Args:
            status_file: Pfad zur Status-JSON-Datei (optional)
        """
        self.status_file = status_file or STATUS_FILE
        self._status_cache = self._load_status()
        
        logger.info(f"KB-Status-Tracker initialized: {self.status_file}")
    
    def _load_status(self) -> Dict[str, Any]:
        """Lade Status aus JSON-Datei."""
        if not self.status_file.exists():
            return {}
        
        try:
            with open(self.status_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading KB status: {e}")
            return {}
    
    def _save_status(self):
        """Speichere Status in JSON-Datei."""
        try:
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(self._status_cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving KB status: {e}")
    
    def get_status(self, kb_id: str) -> Dict[str, Any]:
        """
        Hole Status für einen KB-Artikel.
        
        Args:
            kb_id: KB-Artikel-ID
        
        Returns:
            Status-Dict mit status, timestamp, metadata
        """
        return self._status_cache.get(kb_id, {
            "status": "draft",
            "timestamp": None,
            "approved_by": None,
            "synced_to_f13": False,
            "f13_id": None,
            "metadata": {}
        })
    
    def set_status(self, kb_id: str, status: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Setze Status für einen KB-Artikel.
        
        Args:
            kb_id: KB-Artikel-ID
            status: Neuer Status (draft, approved, synced, rejected)
            metadata: Zusätzliche Metadaten (optional)
        
        Returns:
            Aktualisierter Status-Dict
        """
        current_status = self.get_status(kb_id)
        
        # Update Status
        current_status["status"] = status
        current_status["timestamp"] = datetime.now().isoformat()
        
        # Update Metadata
        if metadata:
            current_status["metadata"].update(metadata)
        
        # Spezielle Felder für Status
        if status == "approved":
            current_status["approved_by"] = metadata.get("approved_by", "unknown")
            current_status["approved_at"] = current_status["timestamp"]
        elif status == "synced":
            current_status["synced_to_f13"] = True
            current_status["f13_id"] = metadata.get("f13_id")
            current_status["synced_at"] = current_status["timestamp"]
        
        # Speichere
        self._status_cache[kb_id] = current_status
        self._save_status()
        
        logger.info(f"KB status updated: {kb_id} -> {status}")
        return current_status
    
    def approve(self, kb_id: str, approved_by: str = "user") -> Dict[str, Any]:
        """
        Genehmige einen KB-Artikel.
        
        Args:
            kb_id: KB-Artikel-ID
            approved_by: Genehmiger (optional)
        
        Returns:
            Aktualisierter Status-Dict
        """
        return self.set_status(kb_id, "approved", {
            "approved_by": approved_by
        })
    
    def sync_to_f13(self, kb_id: str, f13_id: str) -> Dict[str, Any]:
        """
        Markiere KB-Artikel als zu F13 gesynced.
        
        Args:
            kb_id: KB-Artikel-ID
            f13_id: F13-Artikel-ID
        
        Returns:
            Aktualisierter Status-Dict
        """
        current_status = self.get_status(kb_id)
        
        # Wenn noch nicht approved, erst approved machen
        if current_status.get("status") != "approved":
            self.approve(kb_id, "auto_on_sync")
        
        return self.set_status(kb_id, "synced", {
            "f13_id": f13_id
        })
    
    def get_all_statuses(self) -> Dict[str, Dict[str, Any]]:
        """
        Hole alle Status-Informationen.
        
        Returns:
            Dict mit kb_id -> Status-Dict
        """
        return self._status_cache.copy()
    
    def get_by_status(self, status: str) -> Dict[str, Dict[str, Any]]:
        """
        Hole alle KB-Artikel mit einem bestimmten Status.
        
        Args:
            status: Status (draft, approved, synced)
        
        Returns:
            Dict mit kb_id -> Status-Dict
        """
        return {
            kb_id: status_data
            for kb_id, status_data in self._status_cache.items()
            if status_data.get("status") == status
        }


# Convenience Functions
_tracker = None

def get_tracker() -> KBStatusTracker:
    """Gibt Singleton-Instanz des Status-Trackers zurück."""
    global _tracker
    if _tracker is None:
        _tracker = KBStatusTracker()
    return _tracker


def get_kb_status(kb_id: str) -> Dict[str, Any]:
    """Hole Status für einen KB-Artikel (Convenience Function)."""
    return get_tracker().get_status(kb_id)


def approve_kb(kb_id: str, approved_by: str = "user") -> Dict[str, Any]:
    """Genehmige einen KB-Artikel (Convenience Function)."""
    return get_tracker().approve(kb_id, approved_by)


def sync_kb_to_f13_status(kb_id: str, f13_id: str) -> Dict[str, Any]:
    """Markiere KB-Artikel als zu F13 gesynced (Convenience Function)."""
    return get_tracker().sync_to_f13(kb_id, f13_id)






