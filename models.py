from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.String(20), default='analyst')
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    last_login    = db.Column(db.DateTime)
    is_active_    = db.Column(db.Boolean, default=True)

    @property
    def is_active(self):
        return self.is_active_

    def __repr__(self):
        return f'<User {self.username}>'


class TrafficLog(db.Model):
    __tablename__ = 'traffic_logs'
    id         = db.Column(db.Integer, primary_key=True)
    timestamp  = db.Column(db.DateTime, default=datetime.utcnow)
    src_ip     = db.Column(db.String(45))
    dst_ip     = db.Column(db.String(45))
    protocol   = db.Column(db.String(10))
    service    = db.Column(db.String(30))
    src_port   = db.Column(db.Integer)
    dst_port   = db.Column(db.Integer)
    bytes_sent = db.Column(db.Integer)
    bytes_recv = db.Column(db.Integer)
    duration   = db.Column(db.Float)
    predicted  = db.Column(db.String(20))
    confidence = db.Column(db.Float)
    is_attack  = db.Column(db.Boolean, default=False)


class Alert(db.Model):
    __tablename__ = 'alerts'
    id          = db.Column(db.Integer, primary_key=True)
    timestamp   = db.Column(db.DateTime, default=datetime.utcnow)
    src_ip      = db.Column(db.String(45))
    dst_ip      = db.Column(db.String(45))
    attack_type = db.Column(db.String(30))
    severity    = db.Column(db.String(10))
    confidence  = db.Column(db.Float)
    status      = db.Column(db.String(20), default='open')
    description = db.Column(db.Text)
    resolved_at = db.Column(db.DateTime)
    resolved_by = db.Column(db.Integer, db.ForeignKey('users.id'))


class ModelMetric(db.Model):
    __tablename__ = 'model_metrics'
    id         = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(50))
    accuracy   = db.Column(db.Float)
    precision  = db.Column(db.Float)
    recall     = db.Column(db.Float)
    f1_score   = db.Column(db.Float)
    trained_at = db.Column(db.DateTime, default=datetime.utcnow)


class SystemSetting(db.Model):
    __tablename__ = 'system_settings'
    id    = db.Column(db.Integer, primary_key=True)
    key   = db.Column(db.String(50), unique=True)
    value = db.Column(db.String(255))
