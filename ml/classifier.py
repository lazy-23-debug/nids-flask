import numpy as np
import random
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix
)
import joblib
import os

ATTACK_TYPES = ['Normal', 'DoS', 'Probe', 'R2L', 'U2R']
PROTOCOLS = ['tcp', 'udp', 'icmp']
SERVICES = ['http', 'ftp', 'smtp', 'ssh', 'dns', 'telnet', 'https', 'pop3']
FLAGS = ['SF', 'S0', 'REJ', 'RSTO', 'RSTOS0', 'SH', 'S1', 'S2', 'S3', 'OTH']
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'saved_models')


def generate_synthetic_dataset(n_samples=5000):
    np.random.seed(42)
    data = []
    labels = []

    class_counts = {
        'Normal': int(n_samples * 0.45),
        'DoS':    int(n_samples * 0.30),
        'Probe':  int(n_samples * 0.10),
        'R2L':    int(n_samples * 0.10),
        'U2R':    int(n_samples * 0.05),
    }

    for label, count in class_counts.items():
        for _ in range(count):
            if label == 'Normal':
                row = [
                    np.random.randint(0, 3000),
                    np.random.choice([0, 1, 2]),
                    np.random.choice(range(len(SERVICES))),
                    np.random.choice([0, 5]),
                    np.random.randint(100, 50000),
                    np.random.randint(50, 20000),
                    0,
                    np.random.randint(0, 2),
                    0,
                    np.random.randint(0, 10),
                    0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                    np.random.randint(1, 512),
                    np.random.randint(1, 512),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0.6, 1.0),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.randint(1, 255),
                    np.random.randint(1, 255),
                    np.random.uniform(0.6, 1.0),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.5),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                ]
            elif label == 'DoS':
                row = [
                    np.random.randint(0, 5),
                    np.random.choice([0, 2]),
                    np.random.choice(range(len(SERVICES))),
                    np.random.choice([1, 2, 3]),
                    np.random.randint(0, 1000),
                    0,
                    np.random.choice([0, 1]),
                    np.random.randint(0, 5),
                    0,
                    0,
                    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                    np.random.randint(200, 511),
                    np.random.randint(200, 511),
                    np.random.uniform(0.6, 1.0),
                    np.random.uniform(0.6, 1.0),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0.9, 1.0),
                    np.random.uniform(0, 0.05),
                    np.random.uniform(0, 0.05),
                    np.random.randint(100, 255),
                    np.random.randint(100, 255),
                    np.random.uniform(0.9, 1.0),
                    np.random.uniform(0, 0.05),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.05),
                    np.random.uniform(0.6, 1.0),
                    np.random.uniform(0.6, 1.0),
                    np.random.uniform(0, 0.1),
                    np.random.uniform(0, 0.1),
                ]
            elif label == 'Probe':
                row = [
                    np.random.randint(0, 100),
                    np.random.choice([0, 1, 2]),
                    np.random.choice(range(len(SERVICES))),
                    np.random.choice([0, 1]),
                    np.random.randint(0, 500),
                    np.random.randint(0, 200),
                    0,
                    np.random.randint(0, 3),
                    0,
                    0,
                    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                    np.random.randint(50, 200),
                    np.random.randint(1, 50),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0.1, 0.5),
                    np.random.uniform(0.5, 1.0),
                    np.random.uniform(0.5, 1.0),
                    np.random.randint(50, 255),
                    np.random.randint(1, 50),
                    np.random.uniform(0.1, 0.5),
                    np.random.uniform(0.5, 1.0),
                    np.random.uniform(0.5, 1.0),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                ]
            elif label == 'R2L':
                row = [
                    np.random.randint(100, 10000),
                    np.random.choice([0, 1]),
                    np.random.choice([0, 1, 2, 3]),
                    0,
                    np.random.randint(0, 5000),
                    np.random.randint(0, 5000),
                    0,
                    np.random.randint(0, 2),
                    0,
                    np.random.randint(0, 20),
                    np.random.randint(0, 5), 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                    np.random.randint(1, 10),
                    np.random.randint(1, 10),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0.5, 1.0),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.randint(1, 10),
                    np.random.randint(1, 10),
                    np.random.uniform(0.5, 1.0),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                ]
            else:  # U2R
                row = [
                    np.random.randint(0, 500),
                    0,
                    np.random.choice([0, 1]),
                    0,
                    np.random.randint(0, 2000),
                    np.random.randint(0, 2000),
                    0,
                    0,
                    np.random.randint(0, 3),
                    np.random.randint(5, 30),
                    0, 1,
                    np.random.randint(5, 20),
                    np.random.choice([0, 1]),
                    np.random.choice([0, 1]),
                    np.random.randint(0, 5),
                    np.random.randint(0, 5),
                    np.random.choice([0, 1]),
                    np.random.randint(0, 5),
                    0,
                    0, 0,
                    np.random.randint(1, 5),
                    np.random.randint(1, 5),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0.5, 1.0),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.randint(1, 10),
                    np.random.randint(1, 10),
                    np.random.uniform(0.5, 1.0),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.3),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                    np.random.uniform(0, 0.2),
                ]
            data.append(row)
            labels.append(label)

    return np.array(data), np.array(labels)


class NIDs:
    def __init__(self):
        self.models = {
            'random_forest':   RandomForestClassifier(n_estimators=100, random_state=42),
            'decision_tree':   DecisionTreeClassifier(random_state=42),
            'knn':             KNeighborsClassifier(n_neighbors=5),
            'naive_bayes':     GaussianNB(),
        }
        self.scaler = StandardScaler()
        self.le = LabelEncoder()
        self.trained = False
        self.metrics = {}
        os.makedirs(MODEL_PATH, exist_ok=True)

    def train(self):
        X, y = generate_synthetic_dataset(5000)
        y_enc = self.le.fit_transform(y)
        X_scaled = self.scaler.fit_transform(X)
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y_enc, test_size=0.2, random_state=42, stratify=y_enc
        )
        for name, model in self.models.items():
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            self.metrics[name] = {
                'accuracy':  round(accuracy_score(y_test, preds) * 100, 2),
                'precision': round(precision_score(y_test, preds, average='weighted', zero_division=0) * 100, 2),
                'recall':    round(recall_score(y_test, preds, average='weighted', zero_division=0) * 100, 2),
                'f1':        round(f1_score(y_test, preds, average='weighted', zero_division=0) * 100, 2),
            }
        self.trained = True
        joblib.dump(self.scaler, os.path.join(MODEL_PATH, 'scaler.pkl'))
        joblib.dump(self.le, os.path.join(MODEL_PATH, 'label_encoder.pkl'))
        for name, model in self.models.items():
            joblib.dump(model, os.path.join(MODEL_PATH, f'{name}.pkl'))
        return self.metrics

    def load(self):
        scaler_path = os.path.join(MODEL_PATH, 'scaler.pkl')
        if not os.path.exists(scaler_path):
            return False
        self.scaler = joblib.load(scaler_path)
        self.le = joblib.load(os.path.join(MODEL_PATH, 'label_encoder.pkl'))
        for name in self.models:
            path = os.path.join(MODEL_PATH, f'{name}.pkl')
            if os.path.exists(path):
                self.models[name] = joblib.load(path)
        self.trained = True
        return True

    def predict(self, features, model_name='random_forest'):
        if not self.trained:
            return None, 0.0
        X = np.array(features).reshape(1, -1)
        X_scaled = self.scaler.transform(X)
        model = self.models.get(model_name, self.models['random_forest'])
        pred = model.predict(X_scaled)[0]
        label = self.le.inverse_transform([pred])[0]
        if hasattr(model, 'predict_proba'):
            conf = float(np.max(model.predict_proba(X_scaled))) * 100
        else:
            conf = 85.0
        return label, round(conf, 1)

    def simulate_traffic(self):
        weights = [0.45, 0.30, 0.10, 0.10, 0.05]
        label = random.choices(ATTACK_TYPES, weights=weights, k=1)[0]
        X, y = generate_synthetic_dataset(50)
        idx = list(y).index(label) if label in list(y) else 0
        features = X[idx].tolist()
        pred_label, confidence = self.predict(features)
        return {
            'src_ip':      f"{random.randint(1,254)}.{random.randint(0,254)}.{random.randint(0,254)}.{random.randint(1,254)}",
            'dst_ip':      f"192.168.{random.randint(0,10)}.{random.randint(1,254)}",
            'protocol':    random.choice(PROTOCOLS),
            'service':     random.choice(SERVICES),
            'src_port':    random.randint(1024, 65535),
            'dst_port':    random.choice([80, 443, 22, 21, 53, 25, 110, 3306]),
            'bytes_sent':  random.randint(0, 65535),
            'bytes_recv':  random.randint(0, 65535),
            'duration':    round(random.uniform(0, 60), 3),
            'actual':      label,
            'predicted':   pred_label or label,
            'confidence':  confidence,
            'is_attack':   label != 'Normal',
        }


nids_engine = NIDs()
