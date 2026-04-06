"""Tests for build automation orchestration."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import pytest
from build_automation import BuildTarget, BuildResult, BuildOrchestrator, get_default_targets


class TestBuildTarget:
    def test_target_creation(self):
        t = BuildTarget(name="lint", source_dir=".", build_cmd=["echo", "ok"])
        assert t.name == "lint"
        assert t.depends_on == []

    def test_target_with_deps(self):
        t = BuildTarget(name="test", source_dir=".", build_cmd=["pytest"],
                        depends_on=["lint"])
        assert "lint" in t.depends_on


class TestBuildResult:
    def test_result_success(self):
        r = BuildResult(target="lint", success=True, duration_s=0.5)
        assert r.success is True
        assert r.error is None

    def test_result_failure(self):
        r = BuildResult(target="build", success=False, duration_s=1.0, error="exit code 1")
        assert r.success is False
        assert "exit code" in r.error


class TestBuildOrchestrator:
    def test_init_default(self):
        orch = BuildOrchestrator(env="dev", dry_run=True)
        assert orch.env == "dev"
        assert orch.dry_run is True

    def test_dry_run_no_exec(self):
        orch = BuildOrchestrator(dry_run=True)
        targets = [
            BuildTarget(name="fail-if-run", source_dir=".", build_cmd=["false"])
        ]
        results = orch.build(targets)
        assert all(r.success for r in results)

    def test_dependency_ordering(self):
        orch = BuildOrchestrator(dry_run=True)
        targets = [
            BuildTarget(name="deploy", source_dir=".", build_cmd=["echo"], depends_on=["test"]),
            BuildTarget(name="lint",   source_dir=".", build_cmd=["echo"]),
            BuildTarget(name="test",   source_dir=".", build_cmd=["echo"], depends_on=["lint"]),
        ]
        ordered = orch._resolve_order(targets)
        names = [t.name for t in ordered]
        assert names.index("lint") < names.index("test")
        assert names.index("test") < names.index("deploy")

    def test_summary_structure(self):
        orch = BuildOrchestrator(dry_run=True)
        targets = [BuildTarget(name="check", source_dir=".", build_cmd=["echo", "hi"])]
        orch.build(targets)
        summary = orch.summary()
        assert "passed" in summary
        assert "failed" in summary
        assert "total_duration_s" in summary
        assert "results" in summary

    def test_all_targets_pass_dry_run(self):
        orch = BuildOrchestrator(dry_run=True)
        targets = [
            BuildTarget(name="a", source_dir=".", build_cmd=["echo"]),
            BuildTarget(name="b", source_dir=".", build_cmd=["echo"], depends_on=["a"]),
            BuildTarget(name="c", source_dir=".", build_cmd=["echo"], depends_on=["b"]),
        ]
        results = orch.build(targets)
        assert len(results) == 3
        assert all(r.success for r in results)

    def test_summary_counts(self):
        orch = BuildOrchestrator(dry_run=True)
        targets = [
            BuildTarget(name=f"step-{i}", source_dir=".", build_cmd=["echo"])
            for i in range(5)
        ]
        orch.build(targets)
        summary = orch.summary()
        assert summary["passed"] == 5
        assert summary["failed"] == 0

    def test_checksum_missing_path(self):
        orch = BuildOrchestrator(dry_run=True)
        assert orch._compute_checksum("/nonexistent/path/file.bin") is None

    def test_checksum_none_path(self):
        orch = BuildOrchestrator(dry_run=True)
        assert orch._compute_checksum(None) is None

    def test_default_targets_returned(self):
        targets = get_default_targets(".")
        assert len(targets) >= 1
        names = [t.name for t in targets]
        assert "lint" in names


class TestBuildOrchestratoDryRunArtefact:
    def test_dry_run_artefact_checksum(self):
        orch = BuildOrchestrator(dry_run=True)
        t = BuildTarget(name="build", source_dir=".", build_cmd=["echo"],
                        artefact_path="/tmp/nonexistent.bin")
        results = orch.build([t])
        assert results[0].artefact_checksum == "dry-run"
