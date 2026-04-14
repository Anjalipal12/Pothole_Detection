### Architecture


### Project Structure
pothole_detection/
├── ml_models/
│   ├── sensor_model/         ← Random Forest on accelerometer data
│   │   ├── train.py
│   │   └── model.pkl
│   └── vision_model/         ← YOLOv8 on road images
│       └── train_yolo.py
├── backend/
│   ├── app.py                ← Flask REST API
│   └── fusion.py             ← Combines both model outputs
├── dashboard/
│   └── heatmap.py            ← Folium heatmap generator
├── android_app/              ← Simple Android app (Java)
│   └── MainActivity.java
└── requirements.txt


## step 1: 