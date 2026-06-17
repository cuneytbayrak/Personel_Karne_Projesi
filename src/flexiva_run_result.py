from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_git_commit(project_dir: str | Path | None = None) -> str | None:
    base = (
        Path(project_dir)
        if project_dir is not None
        else Path(__file__).resolve().parents[1]
    )
    try:
        result = subprocess.run(
            ["git", "-C", str(base), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except Exception:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


class FlexivaRunRecorder:
    def __init__(self, project_name: str, *, mode: str | None = None) -> None:
        self.project_name = project_name
        self.started_at = utc_now_iso()
        self.artifacts: list[str] = []
        self.messages: list[str] = []
        self.mode = mode or os.getenv("FLEXIVA_MODE") or "write"

    @property
    def artifact_dir(self) -> Path | None:
        raw = os.getenv("RUN_ARTIFACT_DIR", "").strip()
        return Path(raw) if raw else None

    def add_artifact(self, path: str | Path | None) -> None:
        if not path:
            return
        text = str(path)
        if text not in self.artifacts:
            self.artifacts.append(text)

    def add_artifacts(self, paths: list[str] | tuple[str, ...]) -> None:
        for path in paths:
            self.add_artifact(path)

    def write(
        self,
        *,
        status: str,
        severity: str,
        exit_code: int,
        metrics: dict[str, Any] | None = None,
        error_type: str | None = None,
        error_details: str | None = None,
        messages: list[str] | None = None,
    ) -> Path | None:
        artifact_dir = self.artifact_dir
        if artifact_dir is None:
            return None

        artifact_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": SCHEMA_VERSION,
            "project_name": self.project_name,
            "run_id": os.getenv("FLEXIVA_RUN_ID")
            or f"manual_{datetime.now(timezone.utc):%Y%m%d_%H%M%S}",
            "environment": os.getenv("FLEXIVA_ENV") or os.getenv("ENV") or "prod",
            "mode": self.mode,
            "started_at": self.started_at,
            "finished_at": utc_now_iso(),
            "git_commit": get_git_commit(),
            "severity": severity,
            "status": status,
            "exit_code": exit_code,
            "metrics": metrics or {},
            "artifacts": self.artifacts,
            "config_snapshot_path": os.getenv("FLEXIVA_CONFIG_SNAPSHOT_PATH") or None,
            "business_config_snapshot_path": os.getenv("TOC_KATSAYI_CONFIG_PATH")
            or None,
            "backup_manifest_path": os.getenv("FLEXIVA_BACKUP_MANIFEST_PATH") or None,
            "backup_id": os.getenv("FLEXIVA_BACKUP_ID") or None,
            "error_type": error_type,
            "error_details": error_details,
            "messages": messages if messages is not None else self.messages,
        }
        path = artifact_dir / "run_result.json"
        path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return path
