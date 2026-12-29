"""Initial CLOWNOPS schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-29
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'events',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('host_nickname', sa.String(length=50), nullable=False),
        sa.Column('room_code', sa.String(length=6), nullable=False),
        sa.Column('host_token_hash', sa.String(length=128), nullable=False),
        sa.Column('status', sa.String(length=24), nullable=False, server_default='lobby'),
        sa.Column('teams_allocated', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column('team_count', sa.Integer(), nullable=False, server_default='4'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('room_code', name='uq_events_room_code'),
    )
    op.create_index('ix_events_room_code', 'events', ['room_code'])
    op.create_index('ix_events_status', 'events', ['status'])

    op.create_table(
        'teams',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('event_id', sa.Integer(), sa.ForeignKey('events.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(length=60), nullable=False),
        sa.Column('color_hex', sa.String(length=16), nullable=False, server_default='#8b5cf6'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('event_id', 'name', name='uq_teams_event_name'),
    )
    op.create_index('ix_teams_event_id', 'teams', ['event_id'])

    op.create_table(
        'players',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('event_id', sa.Integer(), sa.ForeignKey('events.id', ondelete='CASCADE'), nullable=False),
        sa.Column('nickname', sa.String(length=40), nullable=False),
        sa.Column('session_token', sa.String(length=128), nullable=False),
        sa.Column('is_connected', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('last_seen_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('session_token', name='uq_players_session_token'),
        sa.UniqueConstraint('event_id', 'nickname', name='uq_players_event_nickname'),
    )
    op.create_index('ix_players_event_id', 'players', ['event_id'])
    op.create_index('ix_players_session_token', 'players', ['session_token'])

    op.create_table(
        'team_members',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('event_id', sa.Integer(), sa.ForeignKey('events.id', ondelete='CASCADE'), nullable=False),
        sa.Column('team_id', sa.Integer(), sa.ForeignKey('teams.id', ondelete='CASCADE'), nullable=False),
        sa.Column('player_id', sa.Integer(), sa.ForeignKey('players.id', ondelete='CASCADE'), nullable=False),
        sa.Column('assigned_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('event_id', 'player_id', name='uq_tm_event_player'),
    )
    op.create_index('ix_team_members_event_id', 'team_members', ['event_id'])
    op.create_index('ix_team_members_team_id', 'team_members', ['team_id'])

    op.create_table(
        'missions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('mode', sa.String(length=32), nullable=False),
        sa.Column('title', sa.String(length=120), nullable=False),
        sa.Column('prompt_text', sa.Text(), nullable=False),
        sa.Column('clues_json', sa.Text(), nullable=True),
        sa.Column('options_json', sa.Text(), nullable=True),
        sa.Column('correct_answer', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_missions_mode', 'missions', ['mode'])

    op.create_table(
        'game_rounds',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('event_id', sa.Integer(), sa.ForeignKey('events.id', ondelete='CASCADE'), nullable=False),
        sa.Column('round_number', sa.Integer(), nullable=False),
        sa.Column('mode', sa.String(length=32), nullable=False),
        sa.Column('mission_id', sa.Integer(), sa.ForeignKey('missions.id', ondelete='SET NULL'), nullable=True),
        sa.Column('status', sa.String(length=24), nullable=False, server_default='active'),
        sa.Column('duration_seconds', sa.Integer(), nullable=False, server_default='60'),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('ends_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('ended_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('event_id', 'round_number', name='uq_rounds_event_num'),
    )
    op.create_index('ix_game_rounds_event_id', 'game_rounds', ['event_id'])
    op.create_index('ix_game_rounds_status', 'game_rounds', ['status'])

    op.create_table(
        'player_roles',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('round_id', sa.Integer(), sa.ForeignKey('game_rounds.id', ondelete='CASCADE'), nullable=False),
        sa.Column('player_id', sa.Integer(), sa.ForeignKey('players.id', ondelete='CASCADE'), nullable=False),
        sa.Column('role_name', sa.String(length=40), nullable=False),
        sa.Column('private_clue', sa.Text(), nullable=False),
        sa.Column('is_chaos_agent', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('round_id', 'player_id', name='uq_roles_round_player'),
    )
    op.create_index('ix_player_roles_round_id', 'player_roles', ['round_id'])

    op.create_table(
        'submissions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('round_id', sa.Integer(), sa.ForeignKey('game_rounds.id', ondelete='CASCADE'), nullable=False),
        sa.Column('player_id', sa.Integer(), sa.ForeignKey('players.id', ondelete='CASCADE'), nullable=False),
        sa.Column('team_id', sa.Integer(), sa.ForeignKey('teams.id', ondelete='SET NULL'), nullable=True),
        sa.Column('submission_scope_key', sa.String(length=64), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('is_correct', sa.Boolean(), nullable=True),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('round_id', 'submission_scope_key', name='uq_sub_round_scope'),
    )
    op.create_index('ix_submissions_round_id', 'submissions', ['round_id'])

    op.create_table(
        'votes',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('round_id', sa.Integer(), sa.ForeignKey('game_rounds.id', ondelete='CASCADE'), nullable=False),
        sa.Column('voter_id', sa.Integer(), sa.ForeignKey('players.id', ondelete='CASCADE'), nullable=False),
        sa.Column('target_player_id', sa.Integer(), sa.ForeignKey('players.id', ondelete='CASCADE'), nullable=True),
        sa.Column('target_submission_id', sa.Integer(), sa.ForeignKey('submissions.id', ondelete='CASCADE'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('round_id', 'voter_id', name='uq_votes_round_voter'),
    )
    op.create_index('ix_votes_round_id', 'votes', ['round_id'])

    op.create_table(
        'scores',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('event_id', sa.Integer(), sa.ForeignKey('events.id', ondelete='CASCADE'), nullable=False),
        sa.Column('round_id', sa.Integer(), sa.ForeignKey('game_rounds.id', ondelete='CASCADE'), nullable=False),
        sa.Column('player_id', sa.Integer(), sa.ForeignKey('players.id', ondelete='CASCADE'), nullable=True),
        sa.Column('team_id', sa.Integer(), sa.ForeignKey('teams.id', ondelete='CASCADE'), nullable=True),
        sa.Column('points', sa.Integer(), nullable=False),
        sa.Column('reason', sa.String(length=160), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_scores_event_id', 'scores', ['event_id'])
    op.create_index('ix_scores_round_id', 'scores', ['round_id'])


def downgrade() -> None:
    op.drop_table('scores')
    op.drop_table('votes')
    op.drop_table('submissions')
    op.drop_table('player_roles')
    op.drop_table('game_rounds')
    op.drop_table('missions')
    op.drop_table('team_members')
    op.drop_table('players')
    op.drop_table('teams')
    op.drop_table('events')
