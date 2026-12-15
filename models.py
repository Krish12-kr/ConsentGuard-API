import enum
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Index, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class UserRole(str, enum.Enum):
    USER = "user"
    SERVICE = "service"
    ADMIN = "admin"


class ConsentStatus(str, enum.Enum):
    GRANTED = "granted"
    REVOKED = "revoked"
    EXPIRED = "expired"


class User(Base):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    consents = relationship("ConsentRecord", back_populates="user")


class Purpose(Base):
    __tablename__ = "purposes"
    code = Column(String(64), primary_key=True)
    description = Column(Text, nullable=False)
    legal_basis = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ConsentRecord(Base):
    __tablename__ = "consent_records"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    purpose_code = Column(String(64), ForeignKey("purposes.code"), nullable=False)
    status = Column(Enum(ConsentStatus), default=ConsentStatus.GRANTED, nullable=False)
    granted_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    user = relationship("User", back_populates="consents")
    purpose = relationship("Purpose")
    audit_logs = relationship("ConsentAuditLog", back_populates="consent_record")
    __table_args__ = (Index("ix_consent_user_purpose", "user_id", "purpose_code"),)


class ConsentAuditLog(Base):
    __tablename__ = "consent_audit_logs"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    consent_id = Column(String(36), ForeignKey("consent_records.id"), nullable=False, index=True)
    user_id = Column(String(36), nullable=False, index=True)
    purpose_code = Column(String(64), nullable=False)
    action = Column(String(32), nullable=False)
    actor_id = Column(String(36), nullable=False)
    event_metadata = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    consent_record = relationship("ConsentRecord", back_populates="audit_logs")
