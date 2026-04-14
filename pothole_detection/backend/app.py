from flask import Flask, request, jsonify
from flask_cors import CORS
import sys, os, math

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from ml_models.sensor_model.predictor import SensorPredictor

app = Flask(__name__)
CORS(app)
predictor = SensorPredictor()
detections = []

def calculate_distance(lat1, lng1, lat2, lng2):
    """Do locations ke beech distance calculate karo (meters mein)"""
    R = 6371000
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

@app.route('/')
def home():
    return jsonify({'message': 'Pothole Detection API chal rahi hai!'})

@app.route('/detect', methods=['POST'])
def detect():
    data = request.get_json()
    result = predictor.predict(data)
    if result['is_pothole']:
        detection = {
            'lat'       : data.get('lat', 0),
            'lng'       : data.get('lng', 0),
            'severity'  : result['severity'],
            'confidence': result['confidence'],
            'timestamp' : data.get('timestamp', '')
        }
        detections.append(detection)
        print(f"Pothole detected! {detection}")
    return jsonify(result)

@app.route('/nearby_potholes', methods=['GET'])
def nearby_potholes():
    """
    Current location ke 500 meter andar potholes dhundo
    Phone yeh API call karega har 5 second mein
    """
    try:
        current_lat = float(request.args.get('lat'))
        current_lng = float(request.args.get('lng'))
    except:
        return jsonify({'error': 'lat lng required'}), 400

    nearby = []
    for p in detections:
        distance = calculate_distance(
            current_lat, current_lng,
            p['lat'], p['lng']
        )
        if distance <= 500:
            nearby.append({
                'lat'     : p['lat'],
                'lng'     : p['lng'],
                'severity': p['severity'],
                'distance': round(distance)
            })

    nearby.sort(key=lambda x: x['distance'])

    return jsonify({
        'potholes_ahead' : len(nearby),
        'nearest'        : nearby[0] if nearby else None,
        'all_nearby'     : nearby
    })

@app.route('/potholes', methods=['GET'])
def get_potholes():
    return jsonify({'total': len(detections), 'potholes': detections})

@app.route('/stats', methods=['GET'])
def stats():
    if not detections:
        return jsonify({'message': 'Koi pothole detect nahi hua'})
    high   = sum(1 for d in detections if d['severity'] == 'high')
    medium = sum(1 for d in detections if d['severity'] == 'medium')
    low    = sum(1 for d in detections if d['severity'] == 'low')
    return jsonify({'total': len(detections), 'high': high,
                    'medium': medium, 'low': low})

if __name__ == '__main__':
    # Sample potholes already loaded
    detections.extend([
        {'lat': 26.9124, 'lng': 75.7873, 'severity': 'high',   'confidence': 0.98, 'timestamp': ''},
        {'lat': 26.9150, 'lng': 75.7900, 'severity': 'high',   'confidence': 0.95, 'timestamp': ''},
        {'lat': 26.9200, 'lng': 75.7850, 'severity': 'medium', 'confidence': 0.75, 'timestamp': ''},
        {'lat': 26.9080, 'lng': 75.7920, 'severity': 'high',   'confidence': 0.92, 'timestamp': ''},
    ])
    print("Flask server shuru ho raha hai...")
    print("URL: http://localhost:5000")
    app.run(debug=True, port=5000)