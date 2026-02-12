import pytest
from key_management.rotator import rotate_key
from key_management.providers import FileKeyProvider

def test_rotate_key_simple(tmp_path):
    provider = FileKeyProvider(tmp_path)
    # Create initial key
    old_handle = provider.create_key("old-key")
    
    # Rotate
    new_handle = rotate_key(provider, old_key_id="old-key")
    
    assert new_handle.key_id != old_handle.key_id
    assert (tmp_path / f"{new_handle.key_id}.key").exists()
    assert (tmp_path / f"{old_handle.key_id}.key").exists() # Old key should still exist

def test_rotate_key_no_old(tmp_path):
    provider = FileKeyProvider(tmp_path)
    new_handle = rotate_key(provider)
    assert new_handle.key_id
    assert (tmp_path / f"{new_handle.key_id}.key").exists()
