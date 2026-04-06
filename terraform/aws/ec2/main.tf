variable "instance_type"  { default = "t3.small" }
variable "ami_id"         { default = "ami-0c55b159cbfafe1f0" }
variable "environment"    { default = "dev" }
variable "project"        { default = "avanti-poc" }
variable "subnet_id"      { default = "" }
variable "key_name"       { default = "" }

resource "aws_security_group" "build_agent" {
  name        = "${var.project}-${var.environment}-build-agent-sg"
  description = "Security group for CI build agents"
  vpc_id      = var.subnet_id != "" ? data.aws_subnet.selected[0].vpc_id : null

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project}-${var.environment}-build-agent-sg", Project = var.project }
}

resource "aws_launch_template" "build_agent" {
  name_prefix   = "${var.project}-${var.environment}-build-agent-"
  image_id      = var.ami_id
  instance_type = var.instance_type
  key_name      = var.key_name != "" ? var.key_name : null

  user_data = base64encode(<<-EOF
    #!/bin/bash
    set -e
    apt-get update -y
    apt-get install -y docker.io python3-pip git
    systemctl start docker
    systemctl enable docker
    pip3 install awscli
  EOF
  )

  tag_specifications {
    resource_type = "instance"
    tags          = { Name = "${var.project}-${var.environment}-build-agent", Project = var.project }
  }
}

output "launch_template_id" { value = aws_launch_template.build_agent.id }

data "aws_subnet" "selected" {
  count = var.subnet_id != "" ? 1 : 0
  id    = var.subnet_id
}
