const form = document.getElementById('predictionForm');
const resultBox = document.getElementById('result');

form.addEventListener('submit', function(e){
    e.preventDefault();
    
    const formData = new FormData(form);
    const data = {};
    formData.forEach((value, key) => { data[key] = value; });

    // Convert numeric fields to float
    const numericCols = [
        'Crash Speed (km/h)', 'Impact Angle (degrees)', 'Vehicle Age (years)',
        'Driver Age', 'Driver Experience (years)', 'Alcohol Level (BAC%)',
        'Visibility Distance (m)'
    ];
    numericCols.forEach(col => { data[col] = parseFloat(data[col]); });

    fetch('/predict', {
        method: 'POST',
        body: new URLSearchParams(data)
    })
    .then(response => response.json())
    .then(data => {
        if(data.error){
            resultBox.className = 'result-box';
            resultBox.innerHTML = `Error: ${data.error}`;
        } else {
            let riskClass = 'low';
            if(data.risk_level === 'Medium') riskClass = 'medium';
            else if(data.risk_level === 'High') riskClass = 'high';

            resultBox.className = `result-box ${riskClass}`;

            let html = `<strong>Prediction:</strong> ${data.prediction}<br>`;
            if(data.risk_level) html += `<strong>Risk Level:</strong> ${data.risk_level}<br>`;
            if(data.probabilities){
                html += `<strong>Probabilities:</strong><br>`;
                for(const [cls, prob] of Object.entries(data.probabilities)){
                    html += `${cls}: ${(prob*100).toFixed(2)}%<br>`;
                }
            }
            resultBox.innerHTML = html;
        }
    })
    .catch(err => {
        resultBox.className = 'result-box';
        resultBox.innerHTML = `Error: ${err}`;
    });
});
