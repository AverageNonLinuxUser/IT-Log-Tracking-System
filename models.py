#models.py
from datetime import datetime, timezone
import uuid
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.dialects.postgresql import JSONB, UUID
from extensions import db  # Import the shared db instance


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Log(db.Model):
    __tablename__ = 'logs'

    id = db.Column(db.BigInteger, primary_key=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    level = db.Column(db.String(10), nullable=False)
    service_name = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text, nullable=False)
    
    log_metadata = db.Column("metadata", JSONB, nullable=True)
    
    request_id = db.Column(UUID(as_uuid=True), default=uuid.uuid4, nullable=True)
    imported_by = db.Column(db.String(100), db.ForeignKey('users.username'), nullable=False)

    __table_args__ = (
        db.Index("idx_logs_created_at", created_at.desc()),
        db.Index("idx_logs_level", level),
        db.Index("idx_logs_service_name", service_name),
        db.Index("idx_logs_imported_by", imported_by),
        db.Index("idx_logs_metadata", log_metadata, postgresql_using="gin"),
    )

    def __repr__(self):
        return f"<Log {self.level} - {self.service_name} @ {self.created_at}>"