variable "project"     { default = "avanti-poc" }
variable "environment" { default = "dev" }

resource "aws_iam_role" "ci_runner" {
  name = "${var.project}-${var.environment}-ci-runner-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "ec2.amazonaws.com" }
    }]
  })
  tags = { Project = var.project, Env = var.environment }
}

resource "aws_iam_policy" "ecr_push_pull" {
  name = "${var.project}-${var.environment}-ecr-push-pull"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["ecr:GetAuthorizationToken", "ecr:BatchCheckLayerAvailability",
                  "ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage",
                  "ecr:InitiateLayerUpload", "ecr:UploadLayerPart",
                  "ecr:CompleteLayerUpload", "ecr:PutImage"]
      Resource = "*"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ecr_attach" {
  role       = aws_iam_role.ci_runner.name
  policy_arn = aws_iam_policy.ecr_push_pull.arn
}

resource "aws_iam_instance_profile" "ci_runner" {
  name = "${var.project}-${var.environment}-ci-runner-profile"
  role = aws_iam_role.ci_runner.name
}

output "role_arn"              { value = aws_iam_role.ci_runner.arn }
output "instance_profile_name" { value = aws_iam_instance_profile.ci_runner.name }
