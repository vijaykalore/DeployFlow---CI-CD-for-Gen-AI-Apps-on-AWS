from __future__ import annotations
import os
import subprocess
import uuid
from datetime import datetime
from typing import Optional

from app.models import PipelineRun
from app.core.testrunner import TestRunner
from app.aws.deployer import AWSDeployer
from app.core.langchain_app import LangChainApp
from app.core.notify import Notifier

class CICDPipeline:
    def __init__(self):
        self.test_runner = TestRunner()
        self.deployer = AWSDeployer()
        self.app = LangChainApp()
        self.notifier = Notifier()

    def _log(self, run: PipelineRun, message: str):
        ts = datetime.utcnow().isoformat()
        run.logs.append(f"[{ts}] {message}")

    def build(self, run: PipelineRun) -> bool:
        self._log(run, "Building Docker image...")
        image = os.environ.get("IMAGE_NAME", "deployflow:local")
        if os.environ.get("SKIP_DOCKER") == "1":
            self._log(run, "SKIP_DOCKER=1 set; skipping docker build")
            return True
        try:
            subprocess.check_call(["docker", "build", "-t", image, "."])  # requires Docker
            self._log(run, f"Built image {image}")
            return True
        except Exception as e:
            self._log(run, f"Build failed: {e}")
            return False

    def test(self, run: PipelineRun) -> bool:
        self._log(run, "Running tests...")
        ok = self.test_runner.run_tests()
        if ok:
            self._log(run, "All tests passed")
        else:
            self._log(run, "Tests failed")
        return ok

    def deploy(self, run: PipelineRun) -> bool:
        self._log(run, "Deploying to AWS...")
        if os.environ.get("SKIP_AWS") == "1":
            self._log(run, "SKIP_AWS=1 set; skipping AWS deploy")
            return True
        try:
            image_uri = self.deployer.push_image()
            self.deployer.deploy_service(image_uri)
            self._log(run, f"Deployed {image_uri}")
            return True
        except Exception as e:
            self._log(run, f"Deploy failed: {e}")
            return False

    def run_pipeline(self) -> PipelineRun:
        run = PipelineRun(id=str(uuid.uuid4()), status="running", start_time=datetime.utcnow())
        if not self.build(run):
            run.status = "failed"
            run.end_time = datetime.utcnow()
            self.notifier.notify_failure(run)
            return run
        if not self.test(run):
            run.status = "failed"
            run.end_time = datetime.utcnow()
            self.notifier.notify_failure(run)
            return run
        if not self.deploy(run):
            run.status = "failed"
            run.end_time = datetime.utcnow()
            self.notifier.notify_failure(run)
            return run
        run.status = "succeeded"
        run.end_time = datetime.utcnow()
        self.notifier.notify_success(run)
        return run
