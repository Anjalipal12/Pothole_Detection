import pickle
import numpy as np
import os

class SensorPredictor:
    def __init__(self):
        base = os.path.dirname(__file__)
        with open(os.path.join(base, 'model.pkl'), 'rb') as f:
            self.pipeline = pickle.load(f)
        with open(os.path.join(base, 'model_meta.pkl'), 'rb') as f:
            self.meta = pickle.load(f)
        self.threshold = self.meta['threshold']

    def predict(self, data: dict) -> dict:
        ax, ay, az = data['ax'], data['ay'], data['az']
        gx = data.get('gx', 0)
        gy = data.get('gy', 0)
        gz = data.get('gz', 0)
        speed = data.get('speed_kmh', 30)

        features = np.array([[
            ax, abs(ax), ax**2,
            ay, abs(ay), ay**2,
            az, abs(az), az**2,
            gx, abs(gx), gx**2,
            gy, abs(gy), gy**2,
            gz, abs(gz), gz**2,
            abs(az - 9.8),
            np.sqrt(ax**2 + ay**2 + az**2),
            np.sqrt(gx**2 + gy**2 + gz**2),
            speed,
            abs(az - 9.8),
            abs(ax) / (abs(az) + 1e-6),
        ]])

        confidence = float(self.pipeline.predict_proba(features)[0][1])
        is_pothole = confidence >= self.threshold

        az_spike = abs(az - 9.8)
        if az_spike > 8:
            severity = 'high'
        elif az_spike > 4:
            severity = 'medium'
        else:
            severity = 'low'

        return {
            'is_pothole' : bool(is_pothole),
            'confidence' : round(confidence, 3),
            'severity'   : severity if is_pothole else 'none',
            'az_spike'   : round(az_spike, 2),
            'source'     : 'sensor_model'
        }

# Test
if __name__ == '__main__':
    predictor = SensorPredictor()

    print("Test 1 - Normal road:")
    print(predictor.predict({'ax': 0.05, 'ay': 0.03, 'az': 9.82, 'speed_kmh': 40}))

    print("\nTest 2 - Pothole:")
    print(predictor.predict({'ax': 0.45, 'ay': 0.30, 'az': 18.5, 'speed_kmh': 30}))

    print("\nTest 3 - Speed breaker:")
    print(predictor.predict({'ax': 0.1, 'ay': 0.1, 'az': 12.0, 'speed_kmh': 15}))