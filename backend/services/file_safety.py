"""
File Safety Module - Sanitization, validation, and security controls for filesystem operations.
Prevents path traversal attacks, validates file operations, and enforces storage boundaries.
"""

import os
import re
import pathlib
from typing import Tuple

# Base storage directory - all file operations restricted to this directory
BASE_STORAGE_DIR = os.path.join(os.getcwd(), "backend", "storage")

# Allowed subdirectories for artifacts
ALLOWED_ARTIFACT_TYPES = {
    "study": "artifacts/study",
    "assignments": "artifacts/assignments",
    "code": "artifacts/code",
    "reports": "artifacts/reports",
    "career": "artifacts/career",
}


def _ensure_base_storage():
    """Ensure base storage directory exists."""
    os.makedirs(BASE_STORAGE_DIR, exist_ok=True)
    for subdir in ALLOWED_ARTIFACT_TYPES.values():
        path = os.path.join(BASE_STORAGE_DIR, subdir)
        os.makedirs(path, exist_ok=True)


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename: remove dangerous characters, control characters, and path components.
    
    Args:
        filename: Raw filename from user input
        
    Returns:
        Safe filename
        
    Raises:
        ValueError: If filename is empty after sanitization
    """
    if not filename or not isinstance(filename, str):
        raise ValueError("Filename must be a non-empty string")
    
    # Remove path separators and traversal attempts
    filename = filename.replace("\\", "_").replace("/", "_")
    filename = filename.replace("..", "_")
    
    # Remove control characters and null bytes
    filename = "".join(c for c in filename if ord(c) >= 32 or c in "\t\n\r")
    
    # Replace spaces with underscores, allow alphanumeric, dots, hyphens, underscores
    filename = re.sub(r"[^\w\-\.]", "_", filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255 - len(ext)] + ext
    
    # Ensure not empty
    if not filename or filename == "_":
        raise ValueError("Filename sanitization resulted in empty string")
    
    return filename


def validate_path_traversal(user_path: str, base_dir: str = BASE_STORAGE_DIR) -> bool:
    """
    Validate that a user-provided path doesn't escape the base directory.
    
    Args:
        user_path: Path component provided by user
        base_dir: Base directory to restrict to
        
    Returns:
        True if path is safe (within base_dir), False otherwise
    """
    try:
        # Resolve to absolute path
        base_abs = os.path.abspath(base_dir)
        user_abs = os.path.abspath(os.path.join(base_dir, user_path))
        
        # Check if resolved path is within base
        return user_abs.startswith(base_abs + os.sep) or user_abs == base_abs
    except (ValueError, OSError):
        return False


def get_safe_path(artifact_type: str, filename: str) -> Tuple[str, bool]:
    """
    Construct a safe absolute path for artifact storage.
    
    Args:
        artifact_type: Type of artifact (study, assignments, code, reports, career)
        filename: Filename to store
        
    Returns:
        Tuple of (safe_absolute_path, is_valid)
        
    Raises:
        ValueError: If artifact_type is invalid or path is unsafe
    """
    _ensure_base_storage()
    
    # Validate artifact type
    if artifact_type.lower() not in ALLOWED_ARTIFACT_TYPES:
        raise ValueError(f"Invalid artifact type: {artifact_type}")
    
    # Sanitize filename
    safe_filename = sanitize_filename(filename)
    
    # Build subdir path
    subdir = ALLOWED_ARTIFACT_TYPES[artifact_type.lower()]
    artifact_dir = os.path.join(BASE_STORAGE_DIR, subdir)
    
    # Final path
    safe_path = os.path.join(artifact_dir, safe_filename)
    safe_path = os.path.abspath(safe_path)
    
    # Validate no traversal
    if not validate_path_traversal(os.path.relpath(safe_path, BASE_STORAGE_DIR), BASE_STORAGE_DIR):
        raise ValueError("Path traversal attempt detected")
    
    return safe_path, True


def safe_read_file(artifact_type: str, filename: str) -> bytes:
    """
    Safely read a file from artifact storage.
    
    Args:
        artifact_type: Type of artifact
        filename: Filename to read
        
    Returns:
        File contents as bytes
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If path is invalid
    """
    safe_path, _ = get_safe_path(artifact_type, filename)
    
    if not os.path.exists(safe_path):
        raise FileNotFoundError(f"File not found: {filename}")
    
    if not os.path.isfile(safe_path):
        raise ValueError(f"Path is not a file: {filename}")
    
    with open(safe_path, 'rb') as f:
        return f.read()


def safe_write_file(artifact_type: str, filename: str, content: bytes) -> Tuple[str, int]:
    """
    Safely write a file to artifact storage.
    
    Args:
        artifact_type: Type of artifact
        filename: Filename to write
        content: File content as bytes
        
    Returns:
        Tuple of (absolute_path, bytes_written)
        
    Raises:
        ValueError: If path is invalid
    """
    safe_path, _ = get_safe_path(artifact_type, filename)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(safe_path), exist_ok=True)
    
    with open(safe_path, 'wb') as f:
        written = f.write(content)
    
    return safe_path, written


def safe_delete_file(artifact_type: str, filename: str) -> bool:
    """
    Safely delete a file from artifact storage.
    
    Args:
        artifact_type: Type of artifact
        filename: Filename to delete
        
    Returns:
        True if deleted, False if not found
        
    Raises:
        ValueError: If path is invalid
    """
    safe_path, _ = get_safe_path(artifact_type, filename)
    
    if not os.path.exists(safe_path):
        return False
    
    if not os.path.isfile(safe_path):
        raise ValueError(f"Path is not a file: {filename}")
    
    os.remove(safe_path)
    return True


def safe_list_files(artifact_type: str) -> list:
    """
    Safely list files in artifact type directory.
    
    Args:
        artifact_type: Type of artifact
        
    Returns:
        List of filenames (not full paths)
        
    Raises:
        ValueError: If artifact_type is invalid
    """
    if artifact_type.lower() not in ALLOWED_ARTIFACT_TYPES:
        raise ValueError(f"Invalid artifact type: {artifact_type}")
    
    subdir = ALLOWED_ARTIFACT_TYPES[artifact_type.lower()]
    dir_path = os.path.join(BASE_STORAGE_DIR, subdir)
    
    os.makedirs(dir_path, exist_ok=True)
    
    files = []
    try:
        for entry in os.listdir(dir_path):
            full_path = os.path.join(dir_path, entry)
            if os.path.isfile(full_path):
                files.append({
                    "name": entry,
                    "size": os.path.getsize(full_path),
                    "modified": os.path.getmtime(full_path)
                })
    except OSError as e:
        raise ValueError(f"Error listing files: {e}")
    
    return files


def safe_search_files(artifact_type: str, pattern: str) -> list:
    """
    Safely search for files matching a pattern.
    
    Args:
        artifact_type: Type of artifact to search in
        pattern: Regex or glob pattern to match
        
    Returns:
        List of matching filenames
        
    Raises:
        ValueError: If artifact_type is invalid or pattern is invalid
    """
    if artifact_type.lower() not in ALLOWED_ARTIFACT_TYPES:
        raise ValueError(f"Invalid artifact type: {artifact_type}")
    
    try:
        regex = re.compile(pattern, re.IGNORECASE)
    except re.error as e:
        raise ValueError(f"Invalid regex pattern: {e}")
    
    files = safe_list_files(artifact_type)
    matches = [f for f in files if regex.search(f["name"])]
    
    return matches


def get_base_storage_dir() -> str:
    """Get the base storage directory path."""
    _ensure_base_storage()
    return BASE_STORAGE_DIR


def get_artifact_dir(artifact_type: str) -> str:
    """Get the directory path for a specific artifact type."""
    if artifact_type.lower() not in ALLOWED_ARTIFACT_TYPES:
        raise ValueError(f"Invalid artifact type: {artifact_type}")
    subdir = ALLOWED_ARTIFACT_TYPES[artifact_type.lower()]
    return os.path.join(BASE_STORAGE_DIR, subdir)


# Initialize storage on import
_ensure_base_storage()
