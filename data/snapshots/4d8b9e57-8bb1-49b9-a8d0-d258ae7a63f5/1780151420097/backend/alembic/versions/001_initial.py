"""initial

Revision ID: 001
Revises: 
Create Date: 2024-01-15 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # User table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('role', sa.String(length=20), nullable=False, server_default='fan'),
        sa.Column('team', sa.String(length=50), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('avatar_url', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    
    # F1 Cars table
    op.create_table(
        'f1_cars',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('team', sa.String(length=50), nullable=False),
        sa.Column('model_year', sa.Integer(), nullable=False),
        sa.Column('engine', sa.String(length=100), nullable=False),
        sa.Column('horsepower', sa.Integer(), nullable=False),
        sa.Column('top_speed_kmh', sa.Integer(), nullable=False),
        sa.Column('weight_kg', sa.Integer(), nullable=False),
        sa.Column('aerodynamics_score', sa.Float(), nullable=False),
        sa.Column('downforce_kg', sa.Integer(), nullable=False),
        sa.Column('zero_to_100_ms', sa.Float(), nullable=False),
        sa.Column('primary_color', sa.String(length=7), nullable=False, server_default='#000000'),
        sa.Column('secondary_color', sa.String(length=7), nullable=False, server_default='#FF0000'),
        sa.Column('model_url', sa.String(length=500), nullable=True),
        sa.Column('thumbnail_url', sa.String(length=500), nullable=True),
        sa.Column('gallery_urls', postgresql.ARRAY(sa.String(length=500)), nullable=True),
        sa.Column('specs', postgresql.JSONB(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_f1_cars_team'), 'f1_cars', ['team'])
    op.create_index(op.f('ix_f1_cars_model_year'), 'f1_cars', ['model_year'])
    
    # Drivers table
    op.create_table(
        'drivers',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('number', sa.Integer(), nullable=False),
        sa.Column('team', sa.String(length=50), nullable=False),
        sa.Column('nationality', sa.String(length=50), nullable=False),
        sa.Column('birth_date', sa.Date(), nullable=True),
        sa.Column('portrait_url', sa.String(length=500), nullable=True),
        sa.Column('helmet_url', sa.String(length=500), nullable=True),
        sa.Column('bio', sa.Text(), nullable=True),
        sa.Column('stats', postgresql.JSONB(), nullable=True),
        sa.Column('championships', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('race_wins', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('podiums', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('pole_positions', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('fastest_laps', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('number')
    )
    op.create_index(op.f('ix_drivers_team'), 'drivers', ['team'])
    op.create_index(op.f('ix_drivers_nationality'), 'drivers', ['nationality'])
    
    # Races table
    op.create_table(
        'races',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('circuit_name', sa.String(length=100), nullable=False),
        sa.Column('country', sa.String(length=50), nullable=False),
        sa.Column('round_number', sa.Integer(), nullable=False),
        sa.Column('season_year', sa.Integer(), nullable=False),
        sa.Column('date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('track_length_km', sa.Float(), nullable=False),
        sa.Column('laps', sa.Integer(), nullable=False),
        sa.Column('lap_record_time', sa.String(length=20), nullable=True),
        sa.Column('lap_record_holder_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('weather_conditions', sa.String(length=50), nullable=True),
        sa.Column('track_map_url', sa.String(length=500), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='upcoming'),
        sa.Column('broadcast_url', sa.String(length=500), nullable=True),
        sa.Column('highlights_urls', postgresql.ARRAY(sa.String(length=500)), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['lap_record_holder_id'], ['drivers.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_races_season_year'), 'races', ['season_year'])
    op.create_index(op.f('ix_races_status'), 'races', ['status'])
    op.create_index(op.f('ix_races_date'), 'races', ['date'])
    
    # Race Results table
    op.create_table(
        'race_results',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('race_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('driver_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.Column('grid_position', sa.Integer(), nullable=False),
        sa.Column('points', sa.Float(), nullable=False),
        sa.Column('time', sa.String(length=20), nullable=True),
        sa.Column('laps_completed', sa.Integer(), nullable=False),
        sa.Column('fastest_lap_time', sa.String(length=20), nullable=True),
        sa.Column('fastest_lap_number', sa.Integer(), nullable=True),
        sa.Column('pit_stops', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='finished'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['race_id'], ['races.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['driver_id'], ['drivers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('race_id', 'driver_id', name='uq_race_driver')
    )
    op.create_index(op.f('ix_race_results_race_id'), 'race_results', ['race_id'])
    op.create_index(op.f('ix_race_results_driver_id'), 'race_results', ['driver_id'])
    
    # Telemetry Data table
    op.create_table(
        'telemetry_data',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('race_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('driver_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('lap_number', sa.Integer(), nullable=False),
        sa.Column('sector_1_time', sa.Float(), nullable=True),
        sa.Column('sector_2_time', sa.Float(), nullable=True),
        sa.Column('sector_3_time', sa.Float(), nullable=True),
        sa.Column('speed_trap_kmh', sa.Integer(), nullable=True),
        sa.Column('drs_active', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('tire_compound', sa.String(length=20), nullable=True),
        sa.Column('tire_age_laps', sa.Integer(), nullable=True),
        sa.Column('fuel_load_kg', sa.Float(), nullable=True),
        sa.Column('ers_deployed', sa.Float(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['race_id'], ['races.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['driver_id'], ['drivers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_telemetry_data_race_id'), 'telemetry_data', ['race_id'])
    op.create_index(op.f('ix_telemetry_data_driver_id'), 'telemetry_data', ['driver_id'])
    op.create_index(op.f('ix_telemetry_data_timestamp'), 'telemetry_data', ['timestamp'])
    
    # Live Messages table (for WebSocket persistence)
    op.create_table(
        'live_messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('channel', sa.String(length=50), nullable=False),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('payload', postgresql.JSONB(), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_live_messages_channel'), 'live_messages', ['channel'])
    op.create_index(op.f('ix_live_messages_created_at'), 'live_messages', ['created_at'])
    
    # WebSocket Sessions table
    op.create_table(
        'websocket_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('session_id', sa.String(length=100), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('channels', postgresql.ARRAY(sa.String(length=50)), nullable=False),
        sa.Column('client_info', postgresql.JSONB(), nullable=True),
        sa.Column('connected_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_ping_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('disconnected_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('session_id')
    )
    op.create_index(op.f('ix_websocket_sessions_session_id'), 'websocket_sessions', ['session_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_websocket_sessions_session_id'), table_name='websocket_sessions')
    op.drop_table('websocket_sessions')
    op.drop_index(op.f('ix_live_messages_created_at'), table_name='live_messages')
    op.drop_index(op.f('ix_live_messages_channel'), table_name='live_messages')
    op.drop_table('live_messages')
    op.drop_index(op.f('ix_telemetry_data_timestamp'), table_name='telemetry_data')
    op.drop_index(op.f('ix_telemetry_data_driver_id'), table_name='telemetry_data')
    op.drop_index(op.f('ix_telemetry_data_race_id'), table_name='telemetry_data')
    op.drop_table('telemetry_data')
    op.drop_index(op.f('ix_race_results_driver_id'), table_name='race_results')
    op.drop_index(op.f('ix_race_results_race_id'), table_name='race_results')
    op.drop_table('race_results')
    op.drop_index(op.f('ix_races_date'), table_name='races')
    op.drop_index(op.f('ix_races_status'), table_name='races')
    op.drop_index(op.f('ix_races_season_year'), table_name='races')
    op.drop_table('races')
    op.drop_index(op.f('ix_drivers_nationality'), table_name='drivers')
    op.drop_index(op.f('ix_drivers_team'), table_name='drivers')
    op.drop_table('drivers')
    op.drop_index(op.f('ix_f1_cars_model_year'), table_name='f1_cars')
    op.drop_index(op.f('ix_f1_cars_team'), table_name='f1_cars')
    op.drop_table('f1_cars')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
