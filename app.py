from flask import Flask, render_template, request, jsonify
import pickle
import pandas as pd
import numpy as np

app = Flask(__name__)


# Prediction function
def predict_crash_severity(model_path, input_data, return_probabilities=True):
    """
    Predict crash severity for a single new input row.
    """
    # Load model package
    with open(model_path, 'rb') as f:
        package = pickle.load(f)
    
    # Extract components
    model = package['model']
    ord_enc = package['ordinal_encoder']
    label_encoders = package['label_encoders']
    ordinal_features = package['ordinal_features']
    remaining_features = package['remaining_features']
    feature_order = package['feature_order']
    
    # Convert input to DataFrame
    df = pd.DataFrame([input_data])
    
    # Fill missing categorical values
    for col in df.columns:
        if df[col].isnull().any():
            df[col] = df[col].fillna('Unknown')
    
    # Encode ordinal features
    df[ordinal_features] = ord_enc.transform(df[ordinal_features])
    
    # Encode remaining nominal features
    for col in remaining_features:
        le = label_encoders[col]
        df[col] = df[col].map(lambda x: le.transform([x])[0] if x in le.classes_ else -1)
    
    # Reorder columns
    df = df[feature_order]
    
    # Predict
    prediction = model.predict(df)[0]
    
    result = {'prediction': prediction}
    
    # Probabilities and risk level
    if return_probabilities and hasattr(model, 'predict_proba'):
        probs = model.predict_proba(df)[0]
        class_names = model.classes_
        prob_dict = {cls: float(prob) for cls, prob in zip(class_names, probs)}
        result['probabilities'] = prob_dict
        
        max_prob = max(probs)
        if prediction == 'Fatal' or max_prob > 0.7:
            result['risk_level'] = 'High'
        elif prediction == 'Severe Injury' or max_prob > 0.5:
            result['risk_level'] = 'Medium'
        else:
            result['risk_level'] = 'Low'
    
    return result


# Routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get input data from form
        input_data = {key: request.form[key] for key in request.form}
        
        # Convert numeric fields
        numeric_cols = [
            'Crash Speed (km/h)', 'Impact Angle (degrees)', 'Vehicle Age (years)',
            'Driver Age', 'Driver Experience (years)', 'Alcohol Level (BAC%)',
            'Visibility Distance (m)'
        ]
        for col in numeric_cols:
            input_data[col] = float(input_data[col])
        
        # Predict
        result = predict_crash_severity('Notebooks/best_crash_severity_model.pkl', input_data)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)})


# Run Flask app
if __name__ == "__main__":
    app.run(debug=True)
