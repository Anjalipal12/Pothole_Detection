import folium
from folium.plugins import HeatMap
import requests
import os

SAMPLE_POTHOLES = [
    {'lat': 26.9124, 'lng': 75.7873, 'severity': 'high',   'confidence': 0.98},
    {'lat': 26.9150, 'lng': 75.7900, 'severity': 'high',   'confidence': 0.95},
    {'lat': 26.9200, 'lng': 75.7850, 'severity': 'medium', 'confidence': 0.75},
    {'lat': 26.9080, 'lng': 75.7920, 'severity': 'high',   'confidence': 0.92},
    {'lat': 26.9300, 'lng': 75.8000, 'severity': 'low',    'confidence': 0.55},
    {'lat': 26.9250, 'lng': 75.7800, 'severity': 'medium', 'confidence': 0.80},
    {'lat': 26.9100, 'lng': 75.7950, 'severity': 'high',   'confidence': 0.99},
    {'lat': 26.9180, 'lng': 75.7820, 'severity': 'low',    'confidence': 0.60},
    {'lat': 26.9050, 'lng': 75.7880, 'severity': 'medium', 'confidence': 0.70},
    {'lat': 26.9350, 'lng': 75.7950, 'severity': 'high',   'confidence': 0.88},
]

def get_potholes():
    try:
        r = requests.get('http://localhost:5000/potholes', timeout=2)
        data = r.json()
        if data['total'] > 0:
            print("API se potholes mile!")
            return data['potholes']
    except:
        pass
    print("Sample data use kar raha hai...")
    return SAMPLE_POTHOLES

def severity_color(severity):
    colors = {'high': 'red', 'medium': 'orange', 'low': 'green'}
    return colors.get(severity, 'blue')

def create_heatmap():
    potholes = get_potholes()

    m = folium.Map(
    location=[26.9124, 75.7873],
    zoom_start=13,
    tiles='https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
    attr='CartoDB'
)

    heat_data = [[p['lat'], p['lng'], 1.0] for p in potholes]
    HeatMap(
        heat_data,
        min_opacity=0.4,
        radius=25,
        blur=15,
        gradient={
            '0.4': 'green',
            '0.6': 'yellow',
            '0.8': 'orange',
            '1.0': 'red'
        }
    ).add_to(m)

    for p in potholes:
        color = severity_color(p['severity'])
        popup_text = (
            "<b>Pothole Detected!</b><br>"
            "Severity: " + p['severity'].upper() + "<br>"
            "Confidence: " + str(round(p['confidence'] * 100)) + "%<br>"
            "Lat: " + str(p['lat']) + "<br>"
            "Lng: " + str(p['lng'])
        )
        folium.CircleMarker(
            location=[p['lat'], p['lng']],
            radius=10,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            popup=folium.Popup(popup_text, max_width=200)
        ).add_to(m)

    high   = sum(1 for p in potholes if p['severity'] == 'high')
    medium = sum(1 for p in potholes if p['severity'] == 'medium')
    low    = sum(1 for p in potholes if p['severity'] == 'low')

    stats_html = (
        '<div style="position:fixed;top:10px;right:10px;z-index:1000;'
        'background:white;padding:15px;border-radius:10px;'
        'border:2px solid #333;font-family:Arial;min-width:180px;">'
        '<h3 style="margin:0 0 10px 0;">Road Quality Map</h3>'
        '<p style="margin:4px 0;">Total Potholes: <b>' + str(len(potholes)) + '</b></p>'
        '<p style="margin:4px 0;color:red;">High: <b>' + str(high) + '</b></p>'
        '<p style="margin:4px 0;color:orange;">Medium: <b>' + str(medium) + '</b></p>'
        '<p style="margin:4px 0;color:green;">Low: <b>' + str(low) + '</b></p>'
        '<hr><small style="color:gray;">Crowd-sourced sensor data</small>'
        '</div>'
    )

    m.get_root().html.add_child(folium.Element(stats_html))

    save_path = os.path.join(os.path.dirname(__file__), 'pothole_map.html')
    m.save(save_path)
    print("Map saved!")
    print("Ab dashboard/pothole_map.html file kholo browser mein!")
    return save_path

if __name__ == '__main__':
    create_heatmap()