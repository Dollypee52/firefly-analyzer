# Firefly Analyzer

A Python-based tool that compares **Cloud resources** against **Infrastructure-as-Code (IaC) resources** and generates a JSON report.  
The analyzer identifies whether each resource is:

- **Missing** → exists in Cloud but not in IaC  
- **Match** → identical in both Cloud and IaC  
- **Modified** → exists in both but has differences, with a detailed ChangeLog  

---

##  Features
- Compares two JSON inputs: `cloud.json` and `iac.json`
- Detects Missing, Match, and Modified resources
- Generates `report.json` with detailed results
- Bonus: Uploads the report to a mock **S3 bucket** using LocalStack + Docker

