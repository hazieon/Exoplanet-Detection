from pathlib import Path
from flask import Flask, request, render_template
import numpy as np
from tensorflow.keras.models import load_model
import joblib

# Initialize Flask app
app = Flask(__name__)

# Load model and scaler
BASE_DIR = Path(__file__).resolve().parent
model = load_model(BASE_DIR / "model" / "exoplanet_model.keras")
scaler = joblib.load(BASE_DIR / "model" / "scaler.pkl")

FEATURE_NAMES = [
    "DispositionScore",
    "OrbitalPeriod_days",
    "OrbitalPeriodUpperUnc_days",
    "OrbitalPeriodLowerUnc_days",
    "TransitEpoch_BKJD",
    "TransitEpochUpperUnc_BKJD",
    "TransitEpochLowerUnc_BKJD",
    "ImpactParamete",
    "ImpactParameterUpperUnc",
    "ImpactParameterLowerUnc",
    "TransitDuration_hrs",
    "TransitDurationUpperUnc_hrs",
    "TransitDurationLowerUnc_hrs",
    "TransitDepth_ppm",
    "TransitDepthUpperUnc_ppm",
    "TransitDepthLowerUnc_ppm",
    "PlanetaryRadius_Earthradii",
    "PlanetaryRadiusUpperUnc_Earthradii",
    "PlanetaryRadiusLowerUnc_Earthradii",
    "EquilibriumTemperatureK",
    "InsolationFlux_Earthflux",
    "InsolationFluxUpperUnc_Earthflux",
    "InsolationFluxLowerUnc_Earthflux",
    "TransitSignal-to-Nois",
    "TCEPlanetNumbe",
    "StellarEffectiveTemperatureK",
    "StellarEffectiveTemperatureUpperUncK",
    "StellarEffectiveTemperatureLowerUncK",
    "StellarSurfaceGravity_log10(cm/s**2)",
    "StellarSurfaceGravityUpperUnc_log10(cm/s**2)",
    "StellarSurfaceGravityLowerUnc_log10(cm/s**2)",
    "StellarRadius_Solarradii",
    "StellarRadiusUpperUnc_Solarradii",
    "StellarRadiusLowerUnc_Solarradii",
    "RA_decimaldegrees",
    "Dec_decimaldegrees",
    "Kepler-band_mag",
]
# Home route
@app.route("/")
def index():
    return render_template("index.html")

# Prediction route
@app.route("/predict", methods=["POST"])
def predict():
    try:
        missing = [
            name
            for name in FEATURE_NAMES
            if name not in request.form or request.form[name].strip() == ""
        ]
        if missing:
            raise ValueError(f"Missing required field(s): {', '.join(missing)}")

        features = []
        for name in FEATURE_NAMES:
            try:
                features.append(float(request.form[name]))
            except ValueError:
                raise ValueError(
                    f"Invalid numeric value for '{name}': {request.form[name]!r}"
                )

        features_np = np.array([features])
        features_scaled = scaler.transform(features_np)
        prediction = model.predict(features_scaled)[0][0]
        result = "Exoplanet Detected!" if prediction > 0.5 else "Not an Exoplanet."
        return render_template("index.html", prediction_text=result)
    except Exception as e:
        return render_template("index.html", prediction_text=f"Error: {str(e)}")
# Run app
if __name__ == "__main__":
    app.run(debug=True)
