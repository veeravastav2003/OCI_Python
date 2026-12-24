import oci
import pandas as pd

# Load the OCI configuration from file
# Replace with your OCI profile name
config = oci.config.from_file(profile_name='')

identity_client = oci.identity.IdentityClient(config)
compartments = oci.pagination.list_call_get_all_results(
    identity_client.list_compartments,
    config['tenancy'],
    compartment_id_in_subtree=True,
    access_level='ACCESSIBLE',
    lifecycle_state='ACTIVE'
).data
database_client = oci.database.DatabaseClient(config)
mysql_client = oci.mysql.DbSystemClient(config)
output_data = [('DBCS Name', 'DBCS ID', 'Lifecycle State', 'Compartment Name')]

databases_root = oci.pagination.list_call_get_all_results(
    database_client.list_db_systems,
    config['tenancy']
).data
if databases_root:
    for database in databases_root:
        output_data.append((database.display_name, database.id,
                           database.lifecycle_state, 'Root Compartment'))

for cmp in compartments:
    databases = oci.pagination.list_call_get_all_results(
        database_client.list_db_systems, cmp.id).data
    if databases:
        for database in databases:
            output_data.append(
                (database.display_name, database.id, database.lifecycle_state, cmp.name))

mysql_dbs_root = oci.pagination.list_call_get_all_results(
    mysql_client.list_db_systems,
    config['tenancy']
).data
if mysql_dbs_root:
    for mysql_db in mysql_dbs_root:
        output_data.append((mysql_db.display_name, mysql_db.id,
                           mysql_db.lifecycle_state, 'Root Compartment'))

for cmp in compartments:
    mysql_dbs = oci.pagination.list_call_get_all_results(
        mysql_client.list_db_systems, cmp.id).data
    if mysql_dbs:
        for mysql_db in mysql_dbs:
            output_data.append(
                (mysql_db.display_name, mysql_db.id, mysql_db.lifecycle_state, cmp.name))

# Create a DataFrame from the output data
df = pd.DataFrame(output_data)
df.to_excel('Databases_info_OHB.xlsx', index=False)
print("Database information has been written to Databases_info_OHB.xlsx")
