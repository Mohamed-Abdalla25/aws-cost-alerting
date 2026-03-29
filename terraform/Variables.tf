###############################################################################
# variables.tf
###############################################################################

variable "aws_region" {
  description = "AWS region to deploy resources into"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Prefix applied to every resource name"
  type        = string
  default     = "aws-cost-alerting"
}

variable "cost_threshold" {
  description = "Monthly cost threshold in USD — alert fires if exceeded"
  type        = string
  default     = "10.0"
}

variable "alert_email" {
  description = "Email address to receive cost alerts"
  type        = string
}