variable "name" {
  description = "Name prefix for every resource."
  type        = string
}

variable "region" {
  description = "Region the VPC lives in; used to build the S3 endpoint service name."
  type        = string
}

variable "cidr_block" {
  description = "IPv4 CIDR for the VPC. AWS accepts /16 to /28."
  type        = string

  validation {
    condition = (
      can(cidrhost(var.cidr_block, 0)) &&
      tonumber(split("/", var.cidr_block)[1]) >= 16 &&
      tonumber(split("/", var.cidr_block)[1]) <= 28
    )
    error_message = "cidr_block must be a valid IPv4 CIDR between /16 and /28."
  }
}

variable "azs" {
  description = "Availability Zones, one subnet per tier in each."
  type        = list(string)

  validation {
    condition     = length(var.azs) >= 2 && length(var.azs) == length(distinct(var.azs))
    error_message = "Use at least two distinct Availability Zones."
  }
}

variable "subnet_newbits" {
  description = "Bits added to the VPC prefix for each subnet (4 turns a /16 into /20s)."
  type        = number
  default     = 4
}

variable "single_nat_gateway" {
  description = "One shared NAT gateway (cheaper, but one AZ failure cuts egress for all)."
  type        = bool
  default     = false
}

variable "flow_log_bucket_arn" {
  description = "S3 bucket ARN for VPC flow logs; null disables them."
  type        = string
  default     = null
}

variable "tags" {
  description = "Tags added to every resource."
  type        = map(string)
  default     = {}
}
