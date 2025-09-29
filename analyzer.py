import json
import boto3
import os

# ----------- 1. Load JSON files -----------
def load_json(filename):
    """Open and read a JSON file, return it as a Python object"""
    with open(filename, 'r') as f:
        return json.load(f)

# ----------- 2. Find matching IaC resource -----------
def find_matching_resource(cloud_item, iac_resources):
    """
    Check if this cloud resource exists in the IaC list.
    Assumption: resources have a unique 'id' field.
    """
    for iac_item in iac_resources:
        if iac_item.get("id") == cloud_item.get("id"):
            return iac_item
    return None

# ----------- 3. Compare resources -----------
def compare_resources(cloud_item, iac_item):
    """
    Compare two resources and decide Match, Modified, or Missing.
    """
    if not iac_item:
        # Case 1: IaC resource not found
        return "Missing", []
    
    # Check for property differences
    changelog = []
    for key in cloud_item.keys():
        cloud_value = cloud_item.get(key)
        iac_value = iac_item.get(key)

        if cloud_value != iac_value:
            changelog.append({
                "KeyName": key,
                "CloudValue": cloud_value,
                "IacValue": iac_value
            })

    if not changelog:
        return "Match", []
    else:
        return "Modified", changelog

# ----------- 4. Build full report -----------
def analyze_resources(cloud_resources, iac_resources):
    report = []

    for cloud_item in cloud_resources:
        iac_item = find_matching_resource(cloud_item, iac_resources)
        state, changelog = compare_resources(cloud_item, iac_item)

        report.append({
            "CloudResourceItem": cloud_item,
            "IacResourceItem": iac_item if iac_item else {},
            "State": state,
            "ChangeLog": changelog
        })
    return report

# ----------- 5. Run the program -----------
if __name__ == "__main__":
    cloud_resources = load_json("cloud.json")
    iac_resources = load_json("iac.json")

    result = analyze_resources(cloud_resources, iac_resources)

    with open("report.json", "w") as f:
        json.dump(result, f, indent=4)

    print("✅ Analysis complete! Report saved to report.json")

# Note: AWS SDK (boto3) is imported.
def upload_to_s3(file_name, bucket_name, object_name=None):
    """
    Upload a file to S3 (LocalStack endpoint).
    """
    # Use LocalStack endpoint
    s3 = boto3.client(
        "s3",
        endpoint_url="http://localhost:4566",  # LocalStack S3 URL
        aws_access_key_id="test",              # dummy credentials for LocalStack
        aws_secret_access_key="test",
        region_name="us-east-1"
    )

    if object_name is None:
        object_name = os.path.basename(file_name)

    # Make sure bucket exists
    s3.create_bucket(Bucket=bucket_name)

    # Upload file
    s3.upload_file(file_name, bucket_name, object_name)
    print(f"✅ Uploaded {file_name} to bucket {bucket_name}/{object_name}")


if __name__ == "__main__":
    cloud_resources = load_json("cloud.json")
    iac_resources = load_json("iac.json")

    result = analyze_resources(cloud_resources, iac_resources)

    output_file = "report.json"
    with open(output_file, "w") as f:
        json.dump(result, f, indent=4)

    print("✅ Analysis complete! Report saved to report.json")

    # Bonus: upload to S3 (LocalStack)
    upload_to_s3(output_file, "firefly-reports")
