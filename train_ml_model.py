import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report
import joblib
import json

# Create synthetic packet data for training
# This simulates packet-level features that we can extract from real packets
np.random.seed(42)

# Generate normal traffic
normal_packets = 10000
attack_packets = 5000

# Normal traffic features
normal_data = {
    'size': np.random.normal(500, 200, normal_packets),
    'src_port': np.random.choice([80, 443, 53, 22, 25, 110, 143], normal_packets),
    'dst_port': np.random.choice([80, 443, 53, 22, 25, 110, 143], normal_packets),
    'protocol': np.random.choice(['TCP', 'UDP'], normal_packets, p=[0.8, 0.2]),
    'is_suspicious_port': 0,
    'label': 0  # 0 = normal
}

# Attack traffic features
attack_sizes_large = np.random.normal(2000, 500, attack_packets//2)
attack_sizes_small = np.random.normal(100, 50, attack_packets//2)
attack_data = {
    'size': np.concatenate([attack_sizes_large, attack_sizes_small]),
    'src_port': np.random.choice([22, 23, 3389, 135, 445, 1433, 3306, 5432,
                                 80, 443, 53], attack_packets),
    'dst_port': np.random.choice([22, 23, 3389, 135, 445, 1433, 3306, 5432,
                                 80, 443, 53], attack_packets),
    'protocol': np.random.choice(['TCP', 'UDP', 'ICMP'], attack_packets),
    'is_suspicious_port': 1,
    'label': 1  # 1 = attack
}

# Combine data
df_normal = pd.DataFrame(normal_data)
df_attack = pd.DataFrame(attack_data)
df = pd.concat([df_normal, df_attack], ignore_index=True)

# Encode categorical features
le_protocol = LabelEncoder()
df['protocol_encoded'] = le_protocol.fit_transform(df['protocol'])

# Prepare features
feature_cols = ['size', 'src_port', 'dst_port', 'protocol_encoded', 'is_suspicious_port']
X = df[feature_cols]
y = df['label']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train Random Forest model
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train_scaled, y_train)

# Evaluate
y_pred = rf_model.predict(X_test_scaled)
print("Model Performance:")
print(classification_report(y_test, y_pred))

# Save model and preprocessing objects
joblib.dump(rf_model, 'ml_model.pkl')
joblib.dump(scaler, 'scaler.pkl')
joblib.dump(le_protocol, 'protocol_encoder.pkl')

# Save feature configuration
config = {
    'feature_columns': feature_cols,
    'outcome_mapping': {0: 'normal', 1: 'attack'},
    'protocol_classes': list(le_protocol.classes_)
}

with open('ml_config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("ML model and configuration saved!")
print("- ml_model.pkl")
print("- scaler.pkl")
print("- protocol_encoder.pkl")
print("- ml_config.json")