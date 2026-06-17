from __future__ import annotations

import json

from src.flexiva_run_result import FlexivaRunRecorder


def test_flexiva_run_result_writes_standard_payload(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_ARTIFACT_DIR", str(tmp_path))
    monkeypatch.setenv("FLEXIVA_RUN_ID", "unit_run")
    monkeypatch.setenv("FLEXIVA_ENV", "test")
    monkeypatch.setenv("FLEXIVA_MODE", "write")

    recorder = FlexivaRunRecorder("Personel_Karne_MKRP")
    recorder.add_artifact("karne.pdf")
    path = recorder.write(
        status="success",
        severity="success",
        exit_code=0,
        metrics={"artifacts_written": 1},
    )

    assert path == tmp_path / "run_result.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == 1
    assert payload["project_name"] == "Personel_Karne_MKRP"
    assert payload["run_id"] == "unit_run"
    assert payload["environment"] == "test"
    assert payload["mode"] == "write"
    assert payload["status"] == "success"
    assert payload["severity"] == "success"
    assert payload["exit_code"] == 0
    assert payload["artifacts"] == ["karne.pdf"]
    assert payload["metrics"]["artifacts_written"] == 1
