from __future__ import annotations
import os
import subprocess
import uuid

class AWSDeployer:
    def __init__(self):
        self.region = os.environ.get("AWS_REGION", "us-east-1")
        self.account_id = os.environ.get("AWS_ACCOUNT_ID", "")
        self.repo = os.environ.get("ECR_REPOSITORY", "deployflow")
        self.cluster = os.environ.get("ECS_CLUSTER", "")
        self.service = os.environ.get("ECS_SERVICE", "")
        self.image_name = os.environ.get("IMAGE_NAME", "deployflow")

    def _run(self, cmd: list[str]):
        subprocess.check_call(cmd)

    def push_image(self) -> str:
        tag = os.environ.get("IMAGE_TAG") or str(uuid.uuid4())[:8]
        image_local = f"{self.image_name}:{tag}"
        image_uri = f"{self.account_id}.dkr.ecr.{self.region}.amazonaws.com/{self.repo}:{tag}"
        # Ensure built locally
        self._run(["docker", "build", "-t", image_local, "."])  
    # ECR login should be handled outside in scripts/CI due to shell piping differences
        # Tag + push
        self._run(["docker", "tag", image_local, image_uri])
        self._run(["docker", "push", image_uri])
        return image_uri

    def deploy_service(self, image_uri: str):
        if not self.cluster or not self.service:
            raise RuntimeError("ECS_CLUSTER and ECS_SERVICE must be set")
        # Update ECS service using AWS CLI
        self._run([
            "aws", "ecs", "update-service",
            "--cluster", self.cluster,
            "--service", self.service,
            "--force-new-deployment",
            "--region", self.region,
        ])
