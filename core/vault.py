"""
Encryption utilities for secure data storage
Uses AES-256 encryption via Fernet (symmetric encryption)
"""

import os
import json
import base64
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class Vault:
    """Handles encryption and decryption of user data"""
    
    def __init__(self, username: str, master_password: str):
        """
        Initialize vault with user credentials
        
        Args:
            username: User identifier
            master_password: Master password for key derivation
        """
        self.username = username
        self.data_dir = Path("data") / username
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Derive encryption key from master password
        self.key = self._derive_key(master_password, username)
        self.cipher = Fernet(self.key)
    
    def _derive_key(self, password: str, salt_base: str) -> bytes:
        """
        Derive encryption key from password using PBKDF2
        
        Args:
            password: Master password
            salt_base: Base string for salt generation
            
        Returns:
            32-byte encryption key
        """
        # Use username as salt base for consistency
        salt = salt_base.encode()[:16].ljust(16, b'0')
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    def encrypt_data(self, data: dict) -> bytes:
        """
        Encrypt dictionary data
        
        Args:
            data: Dictionary to encrypt
            
        Returns:
            Encrypted bytes
        """
        json_data = json.dumps(data, indent=2)
        encrypted = self.cipher.encrypt(json_data.encode())
        return encrypted
    
    def decrypt_data(self, encrypted_data: bytes) -> dict:
        """
        Decrypt data back to dictionary
        
        Args:
            encrypted_data: Encrypted bytes
            
        Returns:
            Decrypted dictionary
        """
        try:
            decrypted = self.cipher.decrypt(encrypted_data)
            data = json.loads(decrypted.decode())
            return data
        except Exception as e:
            raise ValueError(f"Failed to decrypt data: {str(e)}")
    
    def save_encrypted_file(self, filename: str, data: dict) -> bool:
        """
        Save encrypted data to file
        
        Args:
            filename: Name of file (without path)
            data: Dictionary to save
            
        Returns:
            True if successful
        """
        try:
            filepath = self.data_dir / filename
            encrypted = self.encrypt_data(data)
            filepath.write_bytes(encrypted)
            return True
        except Exception as e:
            print(f"Error saving encrypted file: {e}")
            return False
    
    def load_encrypted_file(self, filename: str) -> dict:
        """
        Load and decrypt data from file
        
        Args:
            filename: Name of file (without path)
            
        Returns:
            Decrypted dictionary or empty dict if file doesn't exist
        """
        try:
            filepath = self.data_dir / filename
            if not filepath.exists():
                return {}
            
            encrypted = filepath.read_bytes()
            data = self.decrypt_data(encrypted)
            return data
        except Exception as e:
            print(f"Error loading encrypted file: {e}")
            return {}
    
    def file_exists(self, filename: str) -> bool:
        """Check if encrypted file exists"""
        filepath = self.data_dir / filename
        return filepath.exists()
    
    def delete_file(self, filename: str) -> bool:
        """Delete encrypted file"""
        try:
            filepath = self.data_dir / filename
            if filepath.exists():
                filepath.unlink()
            return True
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    def list_files(self) -> list:
        """List all files in user's data directory"""
        try:
            return [f.name for f in self.data_dir.iterdir() if f.is_file()]
        except Exception:
            return []


def generate_password(length: int = 16, use_symbols: bool = True, 
                     use_digits: bool = True, use_uppercase: bool = True) -> str:
    """
    Generate a random secure password
    
    Args:
        length: Password length
        use_symbols: Include special characters
        use_digits: Include numbers
        use_uppercase: Include uppercase letters
        
    Returns:
        Generated password string
    """
    import random
    import string
    
    chars = string.ascii_lowercase
    if use_uppercase:
        chars += string.ascii_uppercase
    if use_digits:
        chars += string.digits
    if use_symbols:
        chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    if len(chars) == 0:
        chars = string.ascii_lowercase
    
    password = ''.join(random.choice(chars) for _ in range(length))
    return password


def calculate_password_strength(password: str) -> tuple:
    """
    Calculate password strength
    
    Args:
        password: Password to analyze
        
    Returns:
        Tuple of (score 0-100, label string)
    """
    score = 0
    length = len(password)
    
    # Length scoring
    if length >= 8:
        score += 20
    if length >= 12:
        score += 10
    if length >= 16:
        score += 10
    
    # Character variety
    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_symbol = any(not c.isalnum() for c in password)
    
    variety = sum([has_lower, has_upper, has_digit, has_symbol])
    score += variety * 15
    
    # Bonus for length
    if length > 20:
        score += 10
    
    score = min(score, 100)
    
    # Determine label
    if score < 30:
        label = "Weak"
    elif score < 60:
        label = "Fair"
    elif score < 80:
        label = "Good"
    else:
        label = "Strong"
    
    return score, label

# Made with Bob
