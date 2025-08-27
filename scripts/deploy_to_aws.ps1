Param(
  [Parameter(Mandatory=$true)] [string]$AWS_REGION,
  [Parameter(Mandatory=$true)] [string]$AWS_ACCOUNT_ID,
  [Parameter(Mandatory=$true)] [string]$ECR_REPOSITORY,
  [Parameter(Mandatory=$true)] [string]$ECS_CLUSTER,
  [Parameter(Mandatory=$true)] [string]$ECS_SERVICE,
  [string]$IMAGE_TAG = "latest"
)

$ErrorActionPreference = "Stop"
$REGISTRY = "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com"

try { aws ecr describe-repositories --repository-names $ECR_REPOSITORY --region $AWS_REGION | Out-Null }
catch { aws ecr create-repository --repository-name $ECR_REPOSITORY --region $AWS_REGION | Out-Null }

aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $REGISTRY

docker build -t "$ECR_REPOSITORY:$IMAGE_TAG" .
docker tag "$ECR_REPOSITORY:$IMAGE_TAG" "$REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG"
docker push "$REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG"

aws ecs update-service --cluster $ECS_CLUSTER --service $ECS_SERVICE --force-new-deployment --region $AWS_REGION
