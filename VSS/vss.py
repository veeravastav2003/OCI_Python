import oci
import pandas as pd
from openpyxl import Workbook, load_workbook
import os

# Load the OCI configuration from file
config = oci.config.from_file()

# Set your compartment ID
cmp_id = ''  # Replace with your compartment OCID

# Create a Vulnerability Scanning client
vss_client = oci.vulnerability_scanning.VulnerabilityScanningClient(config)

# Initialize variables for pagination
page = None
results = []
vss_results = []


def get_scan_instance_vulnerabilities(scan_id):
    try:
        return vss_client.get_host_agent_scan_result(host_agent_scan_result_id=scan_id).data

    except oci.exceptions.ServiceError as e:
        print(f"Service Error: {e.message}")
        return None  # Return None if there's an error

    except Exception as e:
        print(f"An error occurred: {e}")
        return None  # Return None if there's an error


while True:
    # Fetch host agent scan results with pagination
    vss_client_response = vss_client.list_host_agent_scan_results(
        compartment_id=cmp_id,
        page=page  # Set the page for pagination
    )

    # Iterate over each item in the response
    for item in vss_client_response.data.items:
        try:
            compute_client = oci.core.ComputeClient(config)
            compute_client_response = compute_client.get_instance(
                item.instance_id).data
            item.display_name = compute_client_response.display_name  # Set the display name
        except oci.exceptions.ServiceError as e:
            item.display_name = 'Null'  # Set display name to 'Null' if there's an error

    # Add the items to the results list
    results.append(vss_client_response.data.items)

    # Get the next page token
    page = vss_client_response.headers.get(
        'opc-next-page')  # Use the next page token

    # Break if there are no more pages
    if page is None:
        break

for page in results:
    for hostscan in page:
        get_host_scan_instance_vulnerabilities = get_scan_instance_vulnerabilities(
            hostscan.id)
        vss_results.append(
            {hostscan.display_name: get_host_scan_instance_vulnerabilities})

# Define the Excel filename
excel_filename = 'vss_scan_results.xlsx'

# Check if the Excel file already exists
if not os.path.exists(excel_filename):
    # If the file doesn't exist, create a new Workbook
    wb = Workbook()
    # Get the active worksheet (by default, a new workbook has one worksheet)
    ws = wb.active
    # Optionally, you can rename the worksheet (default is "Sheet")
    ws.title = "VSS Results"
    # Save the workbook as an Excel file
    wb.save(excel_filename)

# To track duplicate sheet names
sheet_name_tracker = {}

for vss_data in vss_results:
    instance_name = list(vss_data.keys())[0]
    scan_data = vss_data[instance_name]  # Get the scan result object

    # Handle cases where the display name is 'Null' or a duplicate name
    if instance_name == 'Null' or instance_name in sheet_name_tracker:
        if instance_name in sheet_name_tracker:
            # Increment the counter for duplicates
            sheet_name_tracker[instance_name] += 1
        else:
            sheet_name_tracker[instance_name] = 1
        # Append the counter to make it unique
        instance_name = f"{instance_name}_{sheet_name_tracker[instance_name]}"
    else:
        # Initialize if not tracked before
        sheet_name_tracker[instance_name] = 0

    # Check if the scan data has problems
    if hasattr(scan_data, 'problems'):
        problems_df = pd.DataFrame(scan_data.problems)
    else:
        problems_df = pd.DataFrame()  # Create an empty DataFrame if no problems

    # Extract the scan info for this instance
    vm_info = {
        "compartment_id": scan_data.compartment_id,
        "display_name": scan_data.display_name,
        "highest_problem_severity": scan_data.highest_problem_severity,
        "instance_id": scan_data.instance_id,
        "kernel_version": scan_data.kernel_version,
        "lifecycle_state": scan_data.lifecycle_state,
        "operating_system": scan_data.operating_system,
        "problem_count": scan_data.problem_count,
        "id": scan_data.id,
    }

    # Append data to the existing Excel file
    with pd.ExcelWriter(excel_filename, mode='a', engine='openpyxl', if_sheet_exists='new') as writer:
        # Write the instance info to a sheet
        pd.DataFrame([vm_info]).to_excel(
            writer, sheet_name=instance_name, index=False)

        # Write the problems data to another sheet
        problems_df.to_excel(writer, sheet_name=str(
            instance_name + ' problems'), index=False)

print("Excel file updated successfully!")
