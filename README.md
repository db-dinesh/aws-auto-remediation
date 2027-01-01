# aws-auto-remediation
 Auto remediation of AWS security issues using EventBridge and Lambda

# Automatic Security Guard (AWS Auto Remediation)

A cloud security project on AWS. It finds 4 common security problems and fixes them automatically, in seconds, with no manual work.

## Quick Summary

- What: Auto fix for 4 AWS security problems
- How: EventBridge detects the problem, Lambda (Python) fixes it
- Tools: EventBridge, Lambda, IAM, S3, CloudTrail, Security Groups
- Result: Problems are fixed in seconds, without any person

## Why I made this

In AWS, one small mistake can make an account unsafe. For example, a public S3 bucket can leak data. Checking this by hand every day takes a lot of time. So I made a system that checks and fixes it by itself.

## How it works

Problem happens -> EventBridge sees it -> Lambda fixes it -> Done

1. Someone makes a security mistake in AWS.
2. EventBridge sees this event and starts a Lambda function.
3. The Lambda function (written in Python) fixes the mistake.
4. The log shows what was fixed.

## The 4 problems I fixed

### 1. Public S3 bucket

Problem: An S3 bucket was made public. Anyone on the internet can see the files.

How it works: EventBridge sees the bucket change. It starts Lambda. Lambda turns on Block Public Access, so the bucket becomes private again.

Before:
![S3 before](screenshots/s3-before.png)

Action:
![S3 action](screenshots/s3-action.png)

After:
![S3 after](screenshots/s3-after.png)

### 2. Open security group

Problem: A security group allowed access from everywhere (0.0.0.0/0), for example on port 22. Anyone can try to connect to the server.

How it works: EventBridge sees the new rule. It starts Lambda. Lambda removes the open rule, so the server is safe again.

Before:
![SG before](screenshots/sg-before.png)

Action:
![SG action](screenshots/sg-action.png)

After:
![SG after](screenshots/sg-after.png)

### 3. CloudTrail stopped

Problem: CloudTrail logging was stopped. Without logs, we cannot see who did what in the account.

How it works: EventBridge sees the stop event. It starts Lambda. Lambda starts CloudTrail logging again.

Before:
![CloudTrail before](screenshots/cloudtrail-before.png)

Action:
![CloudTrail action](screenshots/cloudtrail-action.png)

After:
![CloudTrail after](screenshots/cloudtrail-after.png)

### 4. IAM user without MFA

Problem: An IAM user did not have MFA. If the password is stolen, anyone can log in.

How it works: Lambda checks the IAM users. If a user has no MFA, Lambda [sends an email alert / removes console access]. Change this line to what your code really does.

Before:
![IAM before](screenshots/iam-before.png)

Action:
![IAM action](screenshots/iam-action.png)

After:
![IAM after](screenshots/iam-after.png)

## Skills shown in this project

- AWS Lambda with Python
- Event driven setup with EventBridge
- IAM roles with least permission (only what is needed)
- Basic cloud security: S3, Security Groups, CloudTrail, MFA
- Testing and checking logs

## Folders

- lambda - Python code for each fix
- policies - IAM policy JSON files
- screenshots - pictures of each step (Before, Action, After)

## What I learned

- How EventBridge starts a Lambda function
- How an IAM role gives permission to Lambda
- How to fix security problems automatically

## Note

I took help from AI to write the code. I tested everything in my own AWS account and I understand how it works.
understand how it work

 
