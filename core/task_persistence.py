import os
import tarfile
import gzip
from typing import Dict, Any

# Assuming DEFAULT_WORKSPACE_DIR is defined in state_manager.py
# For now, let's redefine it or ensure it's accessible.
DEFAULT_WORKSPACE_DIR = os.path.join(os.path.dirname(__file__), "..", "workspace")

def _compress_workspace(output_filename: str = "workspace.tar.gz") -> Dict[str, Any]:
    """
    Compresses the entire workspace directory into a tar.gz archive.
    """
    if not os.path.isdir(DEFAULT_WORKSPACE_DIR):
        return {"success": False, "message": f"Workspace directory not found: {DEFAULT_WORKSPACE_DIR}"}

    output_path = os.path.join(os.path.dirname(DEFAULT_WORKSPACE_DIR), output_filename)
    try:
        with tarfile.open(output_path, "w:gz") as tar:
            tar.add(DEFAULT_WORKSPACE_DIR, arcname=os.path.basename(DEFAULT_WORKSPACE_DIR))
        return {"success": True, "path": output_path, "message": "Workspace compressed successfully."}
    except Exception as e:
        return {"success": False, "message": f"Error compressing workspace: {e}"}

def _decompress_workspace(archive_path: str) -> Dict[str, Any]:
    """
    Decompresses a tar.gz archive into the workspace directory.
    """
    if not os.path.isfile(archive_path):
        return {"success": False, "message": f"Archive file not found: {archive_path}"}
    
    try:
        with tarfile.open(archive_path, "r:gz") as tar:
            tar.extractall(path=os.path.dirname(DEFAULT_WORKSPACE_DIR)) # Extract to parent of workspace
        return {"success": True, "message": f"Workspace decompressed from {archive_path} successfully."}
    except Exception as e:
        return {"success": False, "message": f"Error decompressing workspace: {e}"}

def upload_workspace_to_gcs(bucket_name: str, destination_blob_name: str, workspace_archive_path: str) -> Dict[str, Any]:
    """
    Uploads the compressed workspace archive to Google Cloud Storage.
    NOTE: Requires google-cloud-storage library and appropriate authentication.
    """
    # from google.cloud import storage # Lazy import

    # Placeholder for actual GCS upload logic
    return {"success": False, "message": "GCS upload is a placeholder functionality."}

def download_workspace_from_gcs(bucket_name: str, source_blob_name: str, destination_archive_path: str) -> Dict[str, Any]:
    """
    Downloads a compressed workspace archive from Google Cloud Storage.
    NOTE: Requires google-cloud-storage library and appropriate authentication.
    """
    # from google.cloud import storage # Lazy import

    # Placeholder for actual GCS download logic
    return {"success": False, "message": "GCS download is a placeholder functionality."}
