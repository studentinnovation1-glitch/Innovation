from flask import Flask, render_template, request, jsonify
import os
from openai import OpenAI

app = Flask(__name__)

# Initialize StepFun AI using the OpenAI-compatible SDK
# Make sure to set your STEPFUN_API_KEY in your Render environment variables!
client = OpenAI(
    api_key=os.environ.get("STEPFUN_API_KEY", "your-key-here"),
    base_url="https://api.stepfun.com/v1"
)

# In-memory storage for the latest data from the ESP32
latest_data = {
    "mq135": 0, "mq4": 0, "hum": 0, "temp": 0, 
    "r": 0, "g": 0, "b": 0, 
    "ai_analysis": "Waiting for enough data to analyze..."
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/update', methods=['POST'])
def update():
    global latest_data
    incoming_data = request.json
    # Update our storage with the new ESP32 readings
    latest_data.update(incoming_data)
    return "OK", 200

@app.route('/get_data')
def get_data():
    return jsonify(latest_data)

@app.route('/analyze', methods=['POST'])
def analyze():
    global latest_data
    # The System Prompt instructs the AI how to behave
    system_prompt = """
    You are an expert AI Food Safety Analyst. 
    Analyze the provided sensor data (MQ135 for CO2/Ammonia, MQ4 for Methane, Temperature, Humidity, and RGB color). 
    Provide a very brief, 2-sentence conclusion on whether the food is likely fresh or spoiling.
    """
    
    user_prompt = f"Current Sensor Readings: {latest_data}"
    
    try:
        response = client.chat.completions.create(
            model="step-1-8k", # Standard StepFun model, adjust if they gave you a different exact name
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=100
        )
        ai_result = response.choices[0].message.content
        latest_data["ai_analysis"] = ai_result
    except Exception as e:
        latest_data["ai_analysis"] = f"AI Error: {str(e)}"
        
    return jsonify({"ai_analysis": latest_data["ai_analysis"]})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)