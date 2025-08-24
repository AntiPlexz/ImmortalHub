from app import db
from datetime import datetime
from sqlalchemy import func

class Key(db.Model):
    """Model for storing generated keys"""
    id = db.Column(db.Integer, primary_key=True)
    key_value = db.Column(db.String(32), unique=True, nullable=False, index=True)
    discord_user_id = db.Column(db.String(32), nullable=False)
    discord_username = db.Column(db.String(64), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    uses_count = db.Column(db.Integer, default=0)
    last_used = db.Column(db.DateTime)
    roblox_user_id = db.Column(db.String(32))  # Optional: to track which Roblox user is using the key
    
    def __repr__(self):
        return f'<Key {self.key_value}>'
    
    def to_dict(self):
        """Convert key to dictionary for JSON responses"""
        return {
            'id': self.id,
            'key': self.key_value,
            'discord_user_id': self.discord_user_id,
            'discord_username': self.discord_username,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active,
            'uses_count': self.uses_count,
            'last_used': self.last_used.isoformat() if self.last_used else None,
            'roblox_user_id': self.roblox_user_id
        }

class KeyUsage(db.Model):
    """Model for tracking key usage history"""
    id = db.Column(db.Integer, primary_key=True)
    key_id = db.Column(db.Integer, db.ForeignKey('key.id'), nullable=False)
    roblox_user_id = db.Column(db.String(32))
    ip_address = db.Column(db.String(45))  # IPv4 or IPv6
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user_agent = db.Column(db.Text)
    
    key = db.relationship('Key', backref=db.backref('usage_history', lazy=True))
    
    def __repr__(self):
        return f'<KeyUsage {self.key_id} at {self.timestamp}>'
