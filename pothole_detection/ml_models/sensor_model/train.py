import numpy as np
import pandas as pd
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.pipeline import Pipeline

# 1. Data load karo
DATA_PATH = os.path.join(os.path.dirname(__file__), '../../data/sample_data/accelerometer_data.csv')
df = pd.read_csv(DATA_PATH)
print(f"Data loaded: {len(df)} rows")

# 2. Features banao
def extract_features(df):
    features = pd.DataFrame()
    for axis in ['ax', 'ay', 'az', 'gx', 'gy', 'gz']:
        features[f'{axis}_mean'] = df[axis]
        features[f'{axis}_abs']  = df[axis].abs()
        features[f'{axis}_sq']   = df[axis] ** 2
    features['az_detrended'] = (df['az'] - 9.8).abs()
    features['accel_mag']    = np.sqrt(df['ax']**2 + df['ay']**2 + df['az']**2)
    features['gyro_mag']     = np.sqrt(df['gx']**2 + df['gy']**2 + df['gz']**2)
    features['speed_kmh']    = df['speed_kmh']
    features['z_spike']      = (df['az'] - 9.8).abs()
    features['xz_ratio']     = df['ax'].abs() / (df['az'].abs() + 1e-6)
    return features

X = extract_features(df)
y = df['label']
print(f"Features ready: {X.shape[1]} features")

# 3. Train/Test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 4. Model train karo
print("\nTraining model...")
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('model', RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    ))
])
pipeline.fit(X_train, y_train)

# 5. Results
y_pred = pipeline.predict(X_test)
y_prob = pipeline.predict_proba(X_test)[:, 1]
print(f"\nAccuracy : {accuracy_score(y_test, y_pred)*100:.1f}%")
print(f"ROC-AUC  : {roc_auc_score(y_test, y_prob):.3f}")
print("\n", classification_report(y_test, y_pred, target_names=['Normal', 'Pothole']))

# 6. Model save karo
model_path = os.path.join(os.path.dirname(__file__), 'model.pkl')
with open(model_path, 'wb') as f:
    pickle.dump(pipeline, f)

meta = {
    'feature_names': X.columns.tolist(),
    'accuracy': accuracy_score(y_test, y_pred),
    'threshold': 0.45
}
meta_path = os.path.join(os.path.dirname(__file__), 'model_meta.pkl')
with open(meta_path, 'wb') as f:
    pickle.dump(meta, f)

print(f"Model saved!")
print("Step 1 DONE!")