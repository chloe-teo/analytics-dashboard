"""
Configuration and initialization module for Visit Tracker API
"""
# Azure configuration commented out - using mock data for now
# import os
# import sys
# from azure.data.tables import TableServiceClient


# def _validate_required_env():
#     """Validate all required environment variables at startup.
#     
#     Fails fast with clear error messages if any required configuration is missing.
#     """
#     missing_vars = []
#     
#     if not os.getenv("AZURE_STORAGE_CONNECTION_STRING"):
#         missing_vars.append("AZURE_STORAGE_CONNECTION_STRING")
#     
#     if missing_vars:
#         error_msg = (
#             f"Missing required environment variable(s): {', '.join(missing_vars)}\n"
#             "Please set these variables before starting the application."
#         )
#         print(f"✗ Configuration Error: {error_msg}", file=sys.stderr)
#         sys.exit(1)


# # Validate configuration at module load time
# _validate_required_env()

# # Azure Storage Account configuration
# AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
# AZURE_TABLE_NAME = os.getenv("AZURE_TABLE_NAME", "visits")  # Optional, uses default

# # Initialize table service client
# table_service_client = None

# try:
#     table_service_client = TableServiceClient.from_connection_string(
#         AZURE_STORAGE_CONNECTION_STRING
#     )
#     # Ensure table exists
#     table_service_client.create_table_if_not_exists(AZURE_TABLE_NAME)
#     print("✓ Azure Table Storage connected successfully")
# except Exception as e:
#     error_msg = f"Failed to initialize Azure Table Storage: {e}"
#     print(f"✗ Startup Error: {error_msg}", file=sys.stderr)
#     sys.exit(1)


# def get_table_client():
#     """Get the table client for the visits table"""
#     if not table_service_client:
#         raise RuntimeError("Azure Table Storage client not initialized")
#     return table_service_client.get_table_client(AZURE_TABLE_NAME)

print("✓ Using mock data (Azure Storage commented out)")
