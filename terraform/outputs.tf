###############################################################################
# outputs.tf
###############################################################################

output "lambda_function_name" {
  description = "Name of the cost checking Lambda function"
  value       = aws_lambda_function.cost_checker.function_name
}

output "lambda_function_arn" {
  description = "ARN of the cost checking Lambda function"
  value       = aws_lambda_function.cost_checker.arn
}

output "sns_topic_arn" {
  description = "ARN of the cost alerts SNS topic"
  value       = aws_sns_topic.cost_alerts.arn
}

output "cloudwatch_rule_name" {
  description = "Name of the CloudWatch Event rule"
  value       = aws_cloudwatch_event_rule.daily_cost_check.name
}