"""
@author prashant dubey
here we are creating the database schema so that we can map the 
model output and the category of the email"""
"""Table	Purpose
users	user + OAuth identity
oauth_tokens	access + refresh tokens
threads	email conversation grouping
emails	raw emails
email_analysis	LLM outputs
attachments	files + extracted text
email_actions	what agent did"""
from sqlalchemy import (
    Column, Integer, String, Text, Float, ForeignKey,
    DateTime, JSON, Boolean, UniqueConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base


# -------------------------------
#  USERS
# -------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255))

    provider = Column(String(50),default="google") 
    provider_user_id = Column(String(255))

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tokens = relationship("OAuthToken", back_populates="user")
    emails = relationship("Email", back_populates="user")


# -------------------------------
#  OAUTH TOKENS
# -------------------------------
class OAuthToken(Base):
    __tablename__ = "oauth_tokens"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))

    access_token = Column(Text)
    refresh_token = Column(Text)

    expires_at = Column(DateTime)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="tokens")


# -------------------------------
#  THREADS
# -------------------------------
class Thread(Base):
    __tablename__ = "threads"

    id = Column(String(255), primary_key=True)  # Gmail threadId

    subject = Column(Text)

    user_id = Column(Integer, ForeignKey("users.id"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    emails = relationship("Email", back_populates="thread")


# -------------------------------
# EMAILS
# -------------------------------
class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)

    gmail_message_id = Column(String(255), unique=True, index=True)
    isprocessed = Column(Boolean,default=False)

    thread_id = Column(String(255), ForeignKey("threads.id"))
    user_id = Column(Integer, ForeignKey("users.id"))

    subject = Column(Text)
    body = Column(Text)
    sender = Column(String(255))

    status = Column(String(20), default="pending")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # relationships
    thread = relationship("Thread", back_populates="emails")
    user = relationship("User", back_populates="emails")
    analyses = relationship("EmailAnalysis", back_populates="email")
    actions = relationship("EmailAction", back_populates="email")
    attachments = relationship("Attachment", back_populates="email")


# -------------------------------
# EMAIL ANALYSIS (LLM Output)
# -------------------------------
class EmailAnalysis(Base):
    __tablename__ = "email_analysis"

    id = Column(Integer, primary_key=True, index=True)

    email_id = Column(Integer, ForeignKey("emails.id", ondelete="CASCADE"))

    category = Column(String(20))     # spam, urgent, normal
    intent = Column(String(50))       # meeting, complaint, etc.
    priority = Column(String(10))     # low, medium, high

    summary = Column(Text)            # compressed version
    entities = Column(JSON)

    confidence = Column(Float)

    model_used = Column(String(50))
    version = Column(Integer, default=1)

    embedding = Column(JSON)  # store vector OR move to FAISS

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    email = relationship("Email", back_populates="analyses")


# -------------------------------
#  ATTACHMENTS
# -------------------------------
class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)

    email_id = Column(Integer, ForeignKey("emails.id", ondelete="CASCADE"))

    file_name = Column(Text)
    file_type = Column(String(50))
    file_path = Column(Text)

    extracted_text = Column(Text)

    embedding = Column(JSON)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    email = relationship("Email", back_populates="attachments")


# -------------------------------
# EMAIL ACTIONS (Agent decisions)
# -------------------------------
class EmailAction(Base):
    __tablename__ = "email_actions"

    id = Column(Integer, primary_key=True, index=True)

    email_id = Column(Integer, ForeignKey("emails.id", ondelete="CASCADE"))

    action_type = Column(String(20))  # reply, classify, schedule, ignore
    content = Column(Text)

    is_executed = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    email = relationship("Email", back_populates="actions")