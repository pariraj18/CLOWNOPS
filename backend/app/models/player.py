from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class Player(Base):
    __tablename__ = 'players'
    __table_args__ = (UniqueConstraint('event_id', 'nickname', name='uq_players_event_nickname'),)

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey('events.id', ondelete='CASCADE'), index=True, nullable=False)
    nickname = Column(String(40), nullable=False)
    session_token = Column(String(128), unique=True, index=True, nullable=False)
    is_connected = Column(Boolean, default=True, nullable=False)
    last_seen_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    event = relationship('Event', back_populates='players')
    team_membership = relationship(
        'TeamMember', back_populates='player', uselist=False, cascade='all, delete-orphan'
    )
