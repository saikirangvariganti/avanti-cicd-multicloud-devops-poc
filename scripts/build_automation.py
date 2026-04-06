"""
Build automation orchestration script.
Handles dependency resolution, parallel compilation support,
and artefact packaging for CI/CD pipeline integration.
"""
import argparse
import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("build_automation")


@dataclass
class BuildTarget:
    name: str
    source_dir: str
    build_cmd: List[str]
    test_cmd: Optional[List[str]] = None
    depends_on: List[str] = field(default_factory=list)
    artefact_path: Optional[str] = None


@dataclass
class BuildResult:
    target: str
    success: bool
    duration_s: float
    artefact_checksum: Optional[str] = None
    error: Optional[str] = None


class BuildOrchestrator:
    """
    Orchestrates multi-target builds with dependency ordering.
    Supports dry-run mode for pipeline validation.
    """

    def __init__(self, env: str = "dev", dry_run: bool = False, parallel: bool = True):
        self.env = env
        self.dry_run = dry_run
        self.parallel = parallel
        self.results: List[BuildResult] = []
        log.info("BuildOrchestrator init: env=%s dry_run=%s parallel=%s", env, dry_run, parallel)

    def _resolve_order(self, targets: List[BuildTarget]) -> List[BuildTarget]:
        """Topological sort of targets by dependency."""
        by_name = {t.name: t for t in targets}
        visited = set()
        order = []

        def visit(t: BuildTarget):
            if t.name in visited:
                return
            for dep in t.depends_on:
                if dep in by_name:
                    visit(by_name[dep])
            visited.add(t.name)
            order.append(t)

        for target in targets:
            visit(target)
        return order

    def _compute_checksum(self, path: str) -> Optional[str]:
        if not path or not os.path.exists(path):
            return None
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()[:16]

    def _run_target(self, target: BuildTarget) -> BuildResult:
        log.info("Building target: %s (dry_run=%s)", target.name, self.dry_run)
        start = time.monotonic()

        if self.dry_run:
            log.info("[DRY RUN] Would run: %s", " ".join(target.build_cmd))
            return BuildResult(
                target=target.name,
                success=True,
                duration_s=0.0,
                artefact_checksum="dry-run",
            )

        try:
            proc = subprocess.run(
                target.build_cmd,
                capture_output=True,
                text=True,
                cwd=target.source_dir,
            )
            duration = time.monotonic() - start

            if proc.returncode != 0:
                log.error("Build failed for %s: %s", target.name, proc.stderr)
                return BuildResult(target=target.name, success=False,
                                   duration_s=duration, error=proc.stderr)

            checksum = self._compute_checksum(target.artefact_path)
            log.info("Target %s succeeded in %.2fs (artefact=%s)", target.name, duration,
                     target.artefact_path or "none")
            return BuildResult(target=target.name, success=True,
                               duration_s=duration, artefact_checksum=checksum)

        except FileNotFoundError as exc:
            duration = time.monotonic() - start
            log.error("Command not found for target %s: %s", target.name, exc)
            return BuildResult(target=target.name, success=False,
                               duration_s=duration, error=str(exc))

    def build(self, targets: List[BuildTarget]) -> List[BuildResult]:
        """Build all targets in dependency order."""
        ordered = self._resolve_order(targets)
        log.info("Build order: %s", [t.name for t in ordered])

        for target in ordered:
            result = self._run_target(target)
            self.results.append(result)
            if not result.success:
                log.error("Stopping build due to failure in target: %s", target.name)
                break

        return self.results

    def summary(self) -> dict:
        passed = sum(1 for r in self.results if r.success)
        failed = sum(1 for r in self.results if not r.success)
        total_time = sum(r.duration_s for r in self.results)
        return {
            "env": self.env,
            "passed": passed,
            "failed": failed,
            "total_duration_s": round(total_time, 2),
            "results": [asdict(r) for r in self.results],
        }


def get_default_targets(source_root: str) -> List[BuildTarget]:
    """Return standard build targets for the platform."""
    return [
        BuildTarget(
            name="lint",
            source_dir=source_root,
            build_cmd=["python", "-m", "flake8", "scripts/", "--max-line-length=120"],
        ),
        BuildTarget(
            name="test",
            source_dir=source_root,
            build_cmd=["python", "-m", "pytest", "tests/", "-v", "--tb=short"],
            depends_on=["lint"],
        ),
    ]


def main():
    parser = argparse.ArgumentParser(description="Build Automation Orchestrator")
    parser.add_argument("--env", default="dev", choices=["dev", "staging", "prod"])
    parser.add_argument("--dry-run", action="store_true", help="Print commands without executing")
    parser.add_argument("--no-parallel", action="store_true", help="Disable parallel builds")
    args = parser.parse_args()

    source_root = str(Path(__file__).parent.parent)
    orchestrator = BuildOrchestrator(
        env=args.env,
        dry_run=args.dry_run,
        parallel=not args.no_parallel,
    )

    targets = get_default_targets(source_root)
    orchestrator.build(targets)
    summary = orchestrator.summary()

    print(json.dumps(summary, indent=2))
    if summary["failed"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
