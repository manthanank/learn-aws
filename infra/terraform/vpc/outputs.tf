output "vpc_id" {
  value = aws_vpc.this.id
}

output "public_subnet_ids" {
  value = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  value = aws_subnet.private[*].id
}

output "isolated_subnet_ids" {
  value = aws_subnet.isolated[*].id
}

output "subnet_cidrs" {
  description = "CIDRs by tier, in AZ order."
  value = {
    public   = aws_subnet.public[*].cidr_block
    private  = aws_subnet.private[*].cidr_block
    isolated = aws_subnet.isolated[*].cidr_block
  }
}
