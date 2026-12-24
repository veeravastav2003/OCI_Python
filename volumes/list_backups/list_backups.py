import oci
from openpyxl import Workbook
from datetime import datetime

# Create a new Excel workbook
wb = Workbook()

profiles = ['']  # Replace with your OCI profile names

# Remove the default sheet created by Workbook if it exists
if "Sheet" in wb.sheetnames:
    default_sheet = wb["Sheet"]
    wb.remove(default_sheet)

# Loop over each profile and create a new sheet in the same workbook
for profile_name in profiles:
    # Set up OCI config for the current profile
    config = oci.config.from_file(profile_name=profile_name)
    result = []
    print(f"Fetching data for profile: {profile_name}")

    # OCI client setup
    identity_client = oci.identity.IdentityClient(config)
    compartments = identity_client.list_compartments(
        compartment_id=config['tenancy'], compartment_id_in_subtree=True).data
    volume_client = oci.core.BlockstorageClient(config)

    # Fetch boot and block volume backups
    for compartment in compartments:
        boot_volume_backups = oci.pagination.list_call_get_all_results(
            volume_client.list_boot_volume_backups, compartment.id).data
        block_volume_backups = oci.pagination.list_call_get_all_results(
            volume_client.list_volume_backups, compartment.id).data

        # Collect backup data
        for boot_volume_backup in boot_volume_backups:
            if boot_volume_backup.source_type == 'MANUAL':
                created_date = boot_volume_backup.time_created.strftime(
                    "%Y-%m-%d")

                try:
                    boot_volume_details = volume_client.get_boot_volume(
                        boot_volume_id=boot_volume_backup.boot_volume_id).data
                    result.append((compartment.name, boot_volume_details.display_name, boot_volume_backup.display_name,
                                  boot_volume_backup.size_in_gbs, boot_volume_backup.defined_tags['Oracle-Tags']['CreatedBy'], created_date))

                except:
                    boot_volume_details = 'Source Volume Deleted!!!!'
                    result.append((compartment.name, boot_volume_details, boot_volume_backup.display_name,
                                  boot_volume_backup.size_in_gbs, boot_volume_backup.defined_tags['Oracle-Tags']['CreatedBy'], created_date))
        for block_volume_backup in block_volume_backups:
            if block_volume_backup.source_type == 'MANUAL':
                created_date = block_volume_backup.time_created.strftime(
                    "%Y-%m-%d")
                try:
                    block_volume_details = volume_client.get_volume(
                        volume_id=block_volume_backup.volume_id).data
                    result.append((compartment.name, block_volume_details.display_name, block_volume_backup.display_name,
                                  block_volume_backup.size_in_gbs, block_volume_backup.defined_tags['Oracle-Tags']['CreatedBy'], created_date))

                except:
                    block_volume_details = 'Source Volume Deleted!!!!'
                    result.append((compartment.name, block_volume_details, block_volume_backup.display_name,
                                  block_volume_backup.size_in_gbs, block_volume_backup.defined_tags['Oracle-Tags']['CreatedBy'], created_date))

    # Create a new sheet for each profile
    ws = wb.create_sheet(title=profile_name)

    # Add headers to the sheet
    headers = ["Compartment Name", "Source Volume Name", "Backup Name",
               "Size in GBs", "Created by", "Creation Date", "No. of Days"]
    ws.append(headers)

    # Get the current date to calculate the number of days
    current_date = datetime.now()

    # Write the data to the sheet
    for row in result:
        compartment_name, source_volume_name, backup_name, size_in_gbs, created_by, creation_date_str = row
        creation_date = datetime.strptime(creation_date_str, "%Y-%m-%d")
        days_since_creation = (current_date - creation_date).days
        ws.append([compartment_name, source_volume_name, backup_name,
                  size_in_gbs, created_by, creation_date_str, days_since_creation])

# Save the workbook with all profile sheets
wb.save("Backup_Data.xlsx")

print("Data has been written to 'Backup_Data.xlsx'")
