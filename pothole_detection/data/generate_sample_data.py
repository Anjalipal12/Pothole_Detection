import numpy as np
import pandas as pd
import os

np.random.seed(42)
rows = []

# Normal road data
for _ in range(300):
    rows.append({
        'ax': np.random.normal(0, 0.15),
        'ay': np.random.normal(0, 0.15),
        'az': np.random.normal(9.8, 0.2),
        'gx': np.random.normal(0, 0.05),
        'gy': np.random.normal(0, 0.05),
        'gz': np.random.normal(0, 0.05),
        'speed_kmh': np.random.uniform(20, 60),
        'label': 0
    })

# Pothole data
for _ in range(200):
    rows.append({
        'ax': np.random.normal(0, 0.4),
        'ay': np.random.normal(0, 0.4),
        'az': np.random.normal(9.8, 0.3) + np.random.uniform(4, 12),
        'gx': np.random.normal(0, 0.3),
        'gy': np.random.normal(0, 0.3),
        'gz': np.random.normal(0, 0.3),
        'speed_kmh': np.random.uniform(10, 50),
        'label': 1
    })

# Speed breaker data
for _ in range(100):
    rows.append({
        'ax': np.random.normal(0, 0.2),
        'ay': np.random.normal(0, 0.2),
        'az': np.random.normal(9.8, 0.2) + np.random.uniform(1.5, 3.5),
        'gx': np.random.normal(0, 0.1),
        'gy': np.random.normal(0, 0.1),
        'gz': np.random.normal(0, 0.1),
        'speed_kmh': np.random.uniform(5, 30),
        'label': 0
    })

# Yeh line fix ki hai — absolute path use kar raha hai
save_path = os.path.join(os.path.dirname(__file__), 'sample_data', 'accelerometer_data.csv')
os.makedirs(os.path.dirname(save_path), exist_ok=True)

df = pd.DataFrame(rows).sample(frac=1).reset_index(drop=True)
df.to_csv(save_path, index=False)
print(f"Done! {len(df)} rows saved.")
print(f"Pothole: {(df.label==1).sum()} | Normal: {(df.label==0).sum()}")