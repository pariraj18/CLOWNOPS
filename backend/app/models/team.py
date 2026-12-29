from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class Team(Base):
    __tablename__ = 'teams'
    __table_args__ = (UniqueConstraint('event_id', 'name', name='uq_teams_event_name'),)

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey('events.id', ondelete='CASCADE'), index=True, nullable=False)
    name = Column(String(60), nullable=False)
    color_hex = Column(String(16), default='#8b5cf6', nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    event = relationship('Event', back_populates='teams')
    members = relationship('TeamMember', back_populates='team', cascade='all, delete-orphan')


class TeamMember(Base):
    __tablename__ = 'team_members'
    __table_args__ = (UniqueConstraint('event_id', 'player_id', name='uq_tm_event_player'),)

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey('events.id', ondelete='CASCADE'), index=True, nullable=False)
    team_id = Column(Integer, ForeignKey('teams.id', ondelete='CASCADE'), index=True, nullable=False)
    player_id = Column(Integer, ForeignKey('players.id', ondelete='CASCADE'), nullable=False)
    assigned_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    team = relationship('Team', back_populates='members')
    player = relationship('Player', back_populates='team_membership')
