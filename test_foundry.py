from analyzer.foundry_client import connect_to_foundry

client, credential = connect_to_foundry()

try:
    print("Successfully connected to Microsoft Foundry!")
    print("Project client:", type(client).__name__)

finally:
    client.close()
    credential.close()
