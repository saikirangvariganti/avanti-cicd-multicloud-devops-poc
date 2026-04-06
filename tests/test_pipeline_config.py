"""Tests for pipeline configuration files (GitHub Actions, Jenkinsfile)."""
import os
import pytest
import yaml

REPO_ROOT = os.path.join(os.path.dirname(__file__), "..")
WORKFLOWS_DIR = os.path.join(REPO_ROOT, ".github", "workflows")
JENKINS_DIR = os.path.join(REPO_ROOT, "jenkins")
DOCKER_DIR = os.path.join(REPO_ROOT, "docker")
PODMAN_DIR = os.path.join(REPO_ROOT, "podman")
TF_AWS_DIR = os.path.join(REPO_ROOT, "terraform", "aws")
TF_AZURE_DIR = os.path.join(REPO_ROOT, "terraform", "azure")


class TestGitHubActionsWorkflow:
    def _load_workflow(self, name: str) -> dict:
        path = os.path.join(WORKFLOWS_DIR, name)
        with open(path) as f:
            return yaml.safe_load(f)

    def test_build_workflow_exists(self):
        assert os.path.exists(os.path.join(WORKFLOWS_DIR, "build.yml"))

    def test_build_workflow_is_valid_yaml(self):
        data = self._load_workflow("build.yml")
        assert isinstance(data, dict)

    def test_build_workflow_has_jobs(self):
        data = self._load_workflow("build.yml")
        assert "jobs" in data

    def test_build_workflow_has_lint_job(self):
        data = self._load_workflow("build.yml")
        assert "lint" in data["jobs"]

    def test_build_workflow_has_test_job(self):
        data = self._load_workflow("build.yml")
        assert "test" in data["jobs"]

    def test_build_workflow_has_docker_job(self):
        data = self._load_workflow("build.yml")
        assert "build-docker" in data["jobs"]

    def test_build_workflow_triggers_push(self):
        data = self._load_workflow("build.yml")
        # PyYAML parses `on:` key as boolean True
        triggers = data.get("on", data.get(True, {}))
        assert "push" in triggers

    def test_build_workflow_triggers_pr(self):
        data = self._load_workflow("build.yml")
        triggers = data.get("on", data.get(True, {}))
        assert "pull_request" in triggers


class TestDockerFiles:
    def test_build_agent_dockerfile_exists(self):
        assert os.path.exists(os.path.join(DOCKER_DIR, "build-agent", "Dockerfile"))

    def test_test_runner_dockerfile_exists(self):
        assert os.path.exists(os.path.join(DOCKER_DIR, "test-runner", "Dockerfile"))


class TestPodmanFiles:
    def test_rootless_containerfile_exists(self):
        assert os.path.exists(os.path.join(PODMAN_DIR, "rootless-builder", "Containerfile"))

    def test_security_hardened_containerfile_exists(self):
        assert os.path.exists(os.path.join(PODMAN_DIR, "security-hardened", "Containerfile"))


class TestTerraformModules:
    def test_aws_eks_module_exists(self):
        assert os.path.exists(os.path.join(TF_AWS_DIR, "eks"))

    def test_aws_ec2_module_exists(self):
        assert os.path.exists(os.path.join(TF_AWS_DIR, "ec2"))

    def test_aws_iam_module_exists(self):
        assert os.path.exists(os.path.join(TF_AWS_DIR, "iam"))

    def test_azure_aks_module_exists(self):
        assert os.path.exists(os.path.join(TF_AZURE_DIR, "aks"))

    def test_azure_vmss_module_exists(self):
        assert os.path.exists(os.path.join(TF_AZURE_DIR, "vmss"))

    def test_azure_acr_module_exists(self):
        assert os.path.exists(os.path.join(TF_AZURE_DIR, "acr"))

    def test_aws_eks_has_main_tf(self):
        assert os.path.exists(os.path.join(TF_AWS_DIR, "eks", "main.tf"))

    def test_azure_aks_has_main_tf(self):
        assert os.path.exists(os.path.join(TF_AZURE_DIR, "aks", "main.tf"))


class TestScripts:
    def test_build_automation_script_exists(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "scripts", "build_automation.py"))

    def test_release_helper_script_exists(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "scripts", "release_helper.sh"))
