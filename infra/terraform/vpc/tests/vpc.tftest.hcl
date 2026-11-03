# Runs offline: the mock provider answers every AWS call, so no credentials
# and no real resources are needed.  terraform init && terraform test

mock_provider "aws" {}

variables {
  name       = "test"
  region     = "us-east-1"
  cidr_block = "10.0.0.0/16"
  azs        = ["us-east-1a", "us-east-1b", "us-east-1c"]
}

run "one_subnet_per_tier_per_az" {
  command = plan

  assert {
    condition     = length(aws_subnet.public) == 3 && length(aws_subnet.private) == 3 && length(aws_subnet.isolated) == 3
    error_message = "Expected three subnets in each tier."
  }

  assert {
    condition     = aws_subnet.public[0].cidr_block == "10.0.0.0/20"
    error_message = "Public subnets start at the bottom of the VPC range."
  }

  assert {
    condition     = aws_subnet.private[0].cidr_block == "10.0.48.0/20"
    error_message = "Private subnets follow the three public /20s (same order as app/network.py)."
  }

  assert {
    condition     = aws_subnet.isolated[2].cidr_block == "10.0.128.0/20"
    error_message = "Last isolated subnet should be 10.0.128.0/20."
  }

  assert {
    condition     = alltrue([for s in aws_subnet.public : s.map_public_ip_on_launch == false])
    error_message = "Public subnets must not hand out public IPv4 addresses by default."
  }
}

run "nat_gateway_per_az_by_default" {
  command = plan

  assert {
    condition     = length(aws_nat_gateway.this) == 3 && length(aws_eip.nat) == 3
    error_message = "Expected one NAT gateway and one Elastic IP per AZ."
  }
}

run "single_nat_gateway_for_dev" {
  command = plan

  variables {
    single_nat_gateway = true
  }

  assert {
    condition     = length(aws_nat_gateway.this) == 1
    error_message = "single_nat_gateway should create exactly one NAT gateway."
  }
}

run "flow_logs_are_optional" {
  command = plan

  assert {
    condition     = length(aws_flow_log.this) == 0
    error_message = "No flow log without a bucket."
  }
}

run "rejects_a_vpc_smaller_than_slash_28" {
  command = plan

  variables {
    cidr_block = "10.0.0.0/29"
  }

  expect_failures = [var.cidr_block]
}

run "rejects_a_single_az" {
  command = plan

  variables {
    azs = ["us-east-1a"]
  }

  expect_failures = [var.azs]
}
