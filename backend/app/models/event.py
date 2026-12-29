from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.orm import relationship

from app.database.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class Event(Base):
    __tablename__ = 'events'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    host_nickname = Column(String(50), nullable=False)
    room_code = Column(String(6), unique=True, index=True, nullable=False)
    host_token_hash = Column(String(128), nullable=False)
    status = Column(String(24), default='lobby', index=True, nullable=False)
    teams_allocated = Column(Boolean, default=False, nullable=False)
    team_count = Column(Integer, default=4, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    teams = relationship('Team', back_populates='event', cascade='all, delete-orphan')
    players = relationship('Player', back_populates='event', cascade='all, delete-orphan')
    rounds = relationship('GameRound', back_populates='event', cascade='all, delete-orphan')
