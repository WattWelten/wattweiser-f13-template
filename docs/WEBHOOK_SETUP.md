# Webhook-Setup für Auto-Sync

**Anleitung zur Einrichtung des automatischen Syncs vom Source-Repository**

## Übersicht

Das F13-Template-Repository wird automatisch synchronisiert, wenn im Source-Repository (`osna-tickets`) Änderungen an F13-Dateien vorgenommen werden.

## Setup

### Schritt 1: GitHub Personal Access Token erstellen

1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. "Generate new token" klicken
3. **Wichtig:** Folgende Scopes aktivieren:
   - `repo` (vollständiger Zugriff)
   - `workflow` (für GitHub Actions)
4. Token generieren und kopieren

### Schritt 2: Secret im Source-Repository setzen

1. Gehe zu: https://github.com/WattWelten/osna-tickets/settings/secrets/actions
2. "New repository secret" klicken
3. Name: `F13_TEMPLATE_TOKEN`
4. Value: Dein Personal Access Token
5. "Add secret" klicken

### Schritt 3: Testen

1. Ändere eine F13-Datei im Source-Repository:
   ```bash
   # Beispiel: Kommentar in f13_client.py hinzufügen
   ```

2. Committe und pushe:
   ```bash
   git add src/integration/f13_client.py
   git commit -m "test: F13-Integration Test"
   git push origin main
   ```

3. Prüfe GitHub Actions:
   - Source-Repository → Actions → "Trigger F13 Template Sync"
   - Template-Repository → Actions → "Auto-Sync from Source Repository"

## Funktionsweise

1. **Push im Source-Repository** → Änderung an F13-Dateien erkannt
2. **Webhook-Trigger** → `repository_dispatch` Event im Template-Repository
3. **Auto-Sync Workflow** → Synchronisiert geänderte Dateien
4. **Commit** → Automatischer Commit im Template-Repository

## Troubleshooting

### Problem: Webhook wird nicht ausgelöst

**Lösung:**
1. Prüfe GitHub Secret `F13_TEMPLATE_TOKEN`
2. Prüfe Token-Berechtigungen (`repo`, `workflow`)
3. Prüfe GitHub Actions Logs im Source-Repository

### Problem: Auto-Sync schlägt fehl

**Lösung:**
1. Prüfe GitHub Actions Logs im Template-Repository
2. Prüfe ob Dateien im Source-Repository existieren
3. Prüfe Git-Berechtigungen

### Problem: Keine Änderungen erkannt

**Lösung:**
1. Prüfe `paths` Filter im Workflow
2. Prüfe ob Dateien wirklich geändert wurden
3. Prüfe Git-Diff

## Manuelle Synchronisation

Falls automatischer Sync nicht funktioniert:

```bash
# Im Template-Repository
gh workflow run auto-sync.yml
```

Oder via GitHub UI:
- Template-Repository → Actions → "Auto-Sync from Source Repository" → "Run workflow"

---

**Letzte Aktualisierung:** Automatisch synchronisiert

