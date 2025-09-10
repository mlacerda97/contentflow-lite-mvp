from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    theme = db.Column(db.String(200), nullable=False)
    business_type = db.Column(db.String(100), nullable=False)
    tone = db.Column(db.String(50), nullable=False)
    caption = db.Column(db.Text, nullable=False)
    hashtags = db.Column(db.Text, nullable=False)
    platform = db.Column(db.String(20), nullable=False, default='Instagram')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Post {self.theme}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'theme': self.theme,
            'business_type': self.business_type,
            'tone': self.tone,
            'caption': self.caption,
            'hashtags': self.hashtags,
            'platform': self.platform,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

