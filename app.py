import os
import random
from datetime import datetime, timedelta
from flask import (
    Flask, render_template, redirect, url_for,
    request, flash, jsonify, session
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, TrafficLog, Alert, ModelMetric, SystemSetting
from ml.classifier import nids_engine, ATTACK_TYPES

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'nids-secret-key-2024-secure')

# Use Render's persistent disk path if set, otherwise fall back to local sqlite file.
db_path = os.environ.get('DATABASE_URL', 'sqlite:///' + os.path.join(
    os.environ.get('DATA_DIR', os.path.dirname(os.path.abspath(__file__))), 'nids.db'
))
app.config['SQLALCHEMY_DATABASE_URI'] = db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'warning'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def severity_for(attack_type):
    return {'DoS': 'High', 'U2R': 'Critical', 'R2L': 'High',
            'Probe': 'Medium', 'Normal': 'Low'}.get(attack_type, 'Low')


def seed_db():
    if User.query.count() == 0:
        admin = User(
            username='admin',
            email='admin@nids.local',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        )
        analyst = User(
            username='analyst',
            email='analyst@nids.local',
            password_hash=generate_password_hash('analyst123'),
            role='analyst'
        )
        db.session.add_all([admin, analyst])
        db.session.commit()

    if TrafficLog.query.count() == 0:
        logs = []
        for i in range(200):
            t = nids_engine.simulate_traffic()
            ts = datetime.utcnow() - timedelta(minutes=random.randint(0, 1440))
            log = TrafficLog(
                timestamp=ts, src_ip=t['src_ip'], dst_ip=t['dst_ip'],
                protocol=t['protocol'], service=t['service'],
                src_port=t['src_port'], dst_port=t['dst_port'],
                bytes_sent=t['bytes_sent'], bytes_recv=t['bytes_recv'],
                duration=t['duration'], predicted=t['predicted'],
                confidence=t['confidence'], is_attack=t['is_attack']
            )
            logs.append(log)
            if t['is_attack']:
                alert = Alert(
                    timestamp=ts, src_ip=t['src_ip'], dst_ip=t['dst_ip'],
                    attack_type=t['predicted'],
                    severity=severity_for(t['predicted']),
                    confidence=t['confidence'],
                    status=random.choice(['open', 'open', 'resolved']),
                    description=f"{t['predicted']} attack detected from {t['src_ip']} targeting {t['dst_ip']} via {t['service']}"
                )
                db.session.add(alert)
        db.session.add_all(logs)
        db.session.commit()

    if SystemSetting.query.count() == 0:
        settings = [
            SystemSetting(key='alert_threshold', value='75'),
            SystemSetting(key='active_model', value='random_forest'),
            SystemSetting(key='monitor_interval', value='5'),
            SystemSetting(key='retention_days', value='30'),
            SystemSetting(key='email_alerts', value='true'),
        ]
        db.session.add_all(settings)
        db.session.commit()


# ── Auth ────────────────────────────────────────────────────────────────────

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            user.last_login = datetime.utcnow()
            db.session.commit()
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'danger')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return render_template('register.html')
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='analyst'
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created. Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


# ── Dashboard ────────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    total_traffic = TrafficLog.query.count()
    total_attacks  = TrafficLog.query.filter_by(is_attack=True).count()
    open_alerts    = Alert.query.filter_by(status='open').count()
    critical_alerts = Alert.query.filter_by(status='open', severity='Critical').count()

    attack_dist = {a: TrafficLog.query.filter_by(predicted=a).count() for a in ATTACK_TYPES}

    recent_alerts = Alert.query.order_by(Alert.timestamp.desc()).limit(8).all()

    hourly = []
    for h in range(24):
        start = datetime.utcnow() - timedelta(hours=24 - h)
        end   = start + timedelta(hours=1)
        normal = TrafficLog.query.filter(
            TrafficLog.timestamp.between(start, end), TrafficLog.is_attack == False
        ).count()
        attacks_ = TrafficLog.query.filter(
            TrafficLog.timestamp.between(start, end), TrafficLog.is_attack == True
        ).count()
        hourly.append({'hour': start.strftime('%H:00'), 'normal': normal, 'attacks': attacks_})

    metrics = ModelMetric.query.order_by(ModelMetric.trained_at.desc()).all()
    return render_template(
        'dashboard.html',
        total_traffic=total_traffic,
        total_attacks=total_attacks,
        open_alerts=open_alerts,
        critical_alerts=critical_alerts,
        attack_dist=attack_dist,
        recent_alerts=recent_alerts,
        hourly=hourly,
        metrics=metrics,
    )


# ── Monitor ──────────────────────────────────────────────────────────────────

@app.route('/monitor')
@login_required
def monitor():
    logs = TrafficLog.query.order_by(TrafficLog.timestamp.desc()).limit(100).all()
    return render_template('monitor.html', logs=logs)


@app.route('/api/traffic/stream')
@login_required
def traffic_stream():
    t = nids_engine.simulate_traffic()
    log = TrafficLog(
        src_ip=t['src_ip'], dst_ip=t['dst_ip'],
        protocol=t['protocol'], service=t['service'],
        src_port=t['src_port'], dst_port=t['dst_port'],
        bytes_sent=t['bytes_sent'], bytes_recv=t['bytes_recv'],
        duration=t['duration'], predicted=t['predicted'],
        confidence=t['confidence'], is_attack=t['is_attack']
    )
    db.session.add(log)
    if t['is_attack']:
        alert = Alert(
            src_ip=t['src_ip'], dst_ip=t['dst_ip'],
            attack_type=t['predicted'],
            severity=severity_for(t['predicted']),
            confidence=t['confidence'],
            description=f"{t['predicted']} attack from {t['src_ip']}"
        )
        db.session.add(alert)
    db.session.commit()
    t['timestamp'] = datetime.utcnow().strftime('%H:%M:%S')
    t['log_id'] = log.id
    return jsonify(t)


# ── Alerts ───────────────────────────────────────────────────────────────────

@app.route('/alerts')
@login_required
def alerts():
    status_filter = request.args.get('status', 'all')
    severity_filter = request.args.get('severity', 'all')
    query = Alert.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    if severity_filter != 'all':
        query = query.filter_by(severity=severity_filter)
    all_alerts = query.order_by(Alert.timestamp.desc()).all()
    return render_template('alerts.html', alerts=all_alerts,
                           status_filter=status_filter, severity_filter=severity_filter)


@app.route('/alerts/<int:alert_id>/resolve', methods=['POST'])
@login_required
def resolve_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    alert.status = 'resolved'
    alert.resolved_at = datetime.utcnow()
    alert.resolved_by = current_user.id
    db.session.commit()
    return jsonify({'success': True})


@app.route('/alerts/<int:alert_id>/delete', methods=['POST'])
@login_required
def delete_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    db.session.delete(alert)
    db.session.commit()
    return jsonify({'success': True})


# ── Analyze ──────────────────────────────────────────────────────────────────

@app.route('/analyze', methods=['GET', 'POST'])
@login_required
def analyze():
    result = None
    if request.method == 'POST':
        active_model = request.form.get('model', 'random_forest')
        try:
            features = [
                float(request.form.get('duration', 0)),
                int(request.form.get('protocol', 0)),
                int(request.form.get('service', 0)),
                int(request.form.get('flag', 0)),
                float(request.form.get('src_bytes', 0)),
                float(request.form.get('dst_bytes', 0)),
                int(request.form.get('land', 0)),
                int(request.form.get('wrong_fragment', 0)),
                int(request.form.get('urgent', 0)),
                int(request.form.get('hot', 0)),
            ] + [0.0] * 31
            label, conf = nids_engine.predict(features, active_model)
            result = {
                'label': label,
                'confidence': conf,
                'is_attack': label != 'Normal',
                'model': active_model,
                'severity': severity_for(label),
            }
        except Exception as e:
            flash(f'Analysis error: {str(e)}', 'danger')
    metrics = {name: m for name, m in nids_engine.metrics.items()}
    return render_template('analyze.html', result=result, metrics=metrics)


# ── Reports ──────────────────────────────────────────────────────────────────

@app.route('/reports')
@login_required
def reports():
    period = request.args.get('period', '7')
    days   = int(period)
    since  = datetime.utcnow() - timedelta(days=days)

    total   = TrafficLog.query.filter(TrafficLog.timestamp >= since).count()
    attacks = TrafficLog.query.filter(TrafficLog.timestamp >= since, TrafficLog.is_attack == True).count()

    by_type = {a: TrafficLog.query.filter(
        TrafficLog.timestamp >= since, TrafficLog.predicted == a
    ).count() for a in ATTACK_TYPES}

    by_protocol = {}
    for p in ['tcp', 'udp', 'icmp']:
        by_protocol[p] = TrafficLog.query.filter(
            TrafficLog.timestamp >= since, TrafficLog.protocol == p
        ).count()

    top_src = db.session.query(
        TrafficLog.src_ip,
        db.func.count(TrafficLog.id).label('cnt')
    ).filter(TrafficLog.timestamp >= since, TrafficLog.is_attack == True
    ).group_by(TrafficLog.src_ip).order_by(db.text('cnt DESC')).limit(5).all()

    return render_template('reports.html', total=total, attacks=attacks,
                           by_type=by_type, by_protocol=by_protocol,
                           top_src=top_src, period=period)


# ── Settings ─────────────────────────────────────────────────────────────────

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        for key in ['alert_threshold', 'active_model', 'monitor_interval',
                    'retention_days', 'email_alerts']:
            val = request.form.get(key)
            if val is not None:
                s = SystemSetting.query.filter_by(key=key).first()
                if s:
                    s.value = val
                else:
                    db.session.add(SystemSetting(key=key, value=val))
        db.session.commit()
        flash('Settings saved successfully.', 'success')
    all_settings = {s.key: s.value for s in SystemSetting.query.all()}
    users = User.query.all()
    return render_template('settings.html', settings=all_settings, users=users)


# ── Train model ──────────────────────────────────────────────────────────────

@app.route('/api/train', methods=['POST'])
@login_required
def train_models():
    metrics = nids_engine.train()
    ModelMetric.query.delete()
    for name, m in metrics.items():
        db.session.add(ModelMetric(
            model_name=name,
            accuracy=m['accuracy'],
            precision=m['precision'],
            recall=m['recall'],
            f1_score=m['f1'],
        ))
    db.session.commit()
    return jsonify({'success': True, 'metrics': metrics})


# ── API stats ─────────────────────────────────────────────────────────────────

@app.route('/api/stats')
@login_required
def api_stats():
    return jsonify({
        'total_traffic': TrafficLog.query.count(),
        'total_attacks':  TrafficLog.query.filter_by(is_attack=True).count(),
        'open_alerts':    Alert.query.filter_by(status='open').count(),
        'attack_dist': {
            a: TrafficLog.query.filter_by(predicted=a).count()
            for a in ATTACK_TYPES
        },
    })


def init_app():
    with app.app_context():
        db.create_all()
        if not nids_engine.load():
            print('[NIDS] Training models…')
            nids_engine.train()
            metrics = nids_engine.metrics
            ModelMetric.query.delete()
            for name, m in metrics.items():
                db.session.add(ModelMetric(
                    model_name=name, accuracy=m['accuracy'],
                    precision=m['precision'], recall=m['recall'],
                    f1_score=m['f1']
                ))
            db.session.commit()
            print('[NIDS] Training complete.')
        seed_db()


# Runs once whether started via `python app.py` (local dev) or via gunicorn (production).
init_app()

if __name__ == '__main__':
    app.run(debug=False, port=int(os.environ.get('PORT', 5050)))
