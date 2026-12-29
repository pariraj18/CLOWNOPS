from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class Mission(Base):
    __tablename__ = 'missions'

    id = Column(Integer, primary_key=True, index=True)
    mode = Column(String(32), index=True, nullable=False)
    title = Column(String(120), nullable=False)
    prompt_text = Column(Text, nullable=False)
    clues_json = Column(Text, nullable=True)
    options_json = Column(Text, nullable=True)
    correct_answer = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class GameRound(Base):
    __tablename__ = 'game_rounds'
    __table_args__ = (UniqueConstraint('event_id', 'round_number', name='uq_rounds_event_num'),)

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey('events.id', ondelete='CASCADE'), index=True, nullable=False)
    round_number = Column(Integer, nullable=False)
    mode = Column(String(32), nullable=False)
    mission_id = Column(Integer, ForeignKey('missions.id', ondelete='SET NULL'), nullable=True)
    status = Column(String(24), default='active', index=True, nullable=False)
    duration_seconds = Column(Integer, default=60, nullable=False)
    started_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    ends_at = Column(DateTime(timezone=True), nullable=False)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    event = relationship('Event', back_populates='rounds')
    mission = relationship('Mission')
    roles = relationship('PlayerRole', back_populates='game_round', cascade='all, delete-orphan')
    submissions = relationship('Submission', back_populates='game_round', cascade='all, delete-orphan')
    votes = relationship('Vote', back_populates='game_round', cascade='all, delete-orphan')


class PlayerRole(Base):
    __tablename__ = 'player_roles'
    __table_args__ = (UniqueConstraint('round_id', 'player_id', name='uq_roles_round_player'),)

    id = Column(Integer, primary_key=True, index=True)
    round_id = Column(Integer, ForeignKey('game_rounds.id', ondelete='CASCADE'), index=True, nullable=False)
    player_id = Column(Integer, ForeignKey('players.id', ondelete='CASCADE'), index=True, nullable=False)
    role_name = Column(String(40), nullable=False)
    private_clue = Column(Text, nullable=False)
    is_chaos_agent = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    game_round = relationship('GameRound', back_populates='roles')
    player = relationship('Player')


class Submission(Base):
    __tablename__ = 'submissions'
    __table_args__ = (UniqueConstraint('round_id', 'submission_scope_key', name='uq_sub_round_scope'),)

    id = Column(Integer, primary_key=True, index=True)
    round_id = Column(Integer, ForeignKey('game_rounds.id', ondelete='CASCADE'), index=True, nullable=False)
    player_id = Column(Integer, ForeignKey('players.id', ondelete='CASCADE'), index=True, nullable=False)
    team_id = Column(Integer, ForeignKey('teams.id', ondelete='SET NULL'), nullable=True)
    submission_scope_key = Column(String(64), nullable=False)
    content = Column(Text, nullable=False)
    is_correct = Column(Boolean, nullable=True)
    submitted_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    game_round = relationship('GameRound', back_populates='submissions')
    player = relationship('Player')
    team = relationship('Team')


class Vote(Base):
    __tablename__ = 'votes'
    __table_args__ = (UniqueConstraint('round_id', 'voter_id', name='uq_votes_round_voter'),)

    id = Column(Integer, primary_key=True, index=True)
    round_id = Column(Integer, ForeignKey('game_rounds.id', ondelete='CASCADE'), index=True, nullable=False)
    voter_id = Column(Integer, ForeignKey('players.id', ondelete='CASCADE'), index=True, nullable=False)
    target_player_id = Column(Integer, ForeignKey('players.id', ondelete='CASCADE'), nullable=True)
    target_submission_id = Column(Integer, ForeignKey('submissions.id', ondelete='CASCADE'), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    game_round = relationship('GameRound', back_populates='votes')


class Score(Base):
    __tablename__ = 'scores'

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey('events.id', ondelete='CASCADE'), index=True, nullable=False)
    round_id = Column(Integer, ForeignKey('game_rounds.id', ondelete='CASCADE'), index=True, nullable=False)
    player_id = Column(Integer, ForeignKey('players.id', ondelete='CASCADE'), index=True, nullable=True)
    team_id = Column(Integer, ForeignKey('teams.id', ondelete='CASCADE'), index=True, nullable=True)
    points = Column(Integer, nullable=False)
    reason = Column(String(160), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
