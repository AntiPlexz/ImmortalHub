import secrets
import string
from app import db
from models import Key
from datetime import datetime
from sqlalchemy import func

class KeyManager:
    """Manages key generation, validation, and operations"""
    
    def __init__(self, key_length=16):
        self.key_length = key_length
        self.chars = string.ascii_letters + string.digits
    
    def generate_key_string(self):
        """Generate a secure random alphanumeric key"""
        return ''.join(secrets.choice(self.chars) for _ in range(self.key_length))
    
    def generate_key(self, discord_user_id, discord_username):
        """Generate and store a new key for a Discord user"""
        # Generate unique key
        while True:
            key_value = self.generate_key_string()
            existing = Key.query.filter_by(key_value=key_value).first()
            if not existing:
                break
        
        # Create new key record
        new_key = Key()
        new_key.key_value = key_value
        new_key.discord_user_id = discord_user_id
        new_key.discord_username = discord_username
        new_key.created_at = datetime.utcnow()
        new_key.is_active = True
        new_key.uses_count = 0
        
        db.session.add(new_key)
        db.session.commit()
        
        return new_key.to_dict()
    
    def get_user_active_key(self, discord_user_id):
        """Get the active key for a Discord user"""
        key = Key.query.filter_by(
            discord_user_id=discord_user_id, 
            is_active=True
        ).first()
        
        return key.to_dict() if key else None
    
    def revoke_user_key(self, discord_user_id):
        """Revoke all active keys for a Discord user"""
        keys = Key.query.filter_by(
            discord_user_id=discord_user_id, 
            is_active=True
        ).all()
        
        if not keys:
            return False
        
        for key in keys:
            key.is_active = False
        
        db.session.commit()
        return True
    
    def validate_key(self, key_value):
        """Validate if a key exists and is active"""
        key = Key.query.filter_by(key_value=key_value, is_active=True).first()
        return key is not None
    
    def get_key_info(self, key_value):
        """Get detailed information about a key"""
        key = Key.query.filter_by(key_value=key_value).first()
        return key.to_dict() if key else None
    
    def get_system_stats(self):
        """Get system-wide statistics"""
        total_keys = Key.query.count()
        active_keys = Key.query.filter_by(is_active=True).count()
        inactive_keys = total_keys - active_keys
        total_uses = db.session.query(func.sum(Key.uses_count)).scalar() or 0
        
        return {
            'total_keys': total_keys,
            'active_keys': active_keys,
            'inactive_keys': inactive_keys,
            'total_uses': total_uses
        }
    
    def cleanup_inactive_keys(self, days_old=30):
        """Clean up inactive keys older than specified days"""
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days_old)
        
        old_keys = Key.query.filter(
            Key.is_active == False,
            Key.created_at < cutoff_date
        ).all()
        
        for key in old_keys:
            db.session.delete(key)
        
        db.session.commit()
        return len(old_keys)
