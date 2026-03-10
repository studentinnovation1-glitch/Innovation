// Setup the Chart
const ctx = document.getElementById('myChart').getContext('2d');
const chart = new Chart(ctx, {
    type: 'line',
    data: { 
        labels: [], 
        datasets: [{ label: 'MQ135 Spoilage Gas Level', data: [], borderColor: '#38bdf8', tension: 0.3 }] 
    }
});

// Function to fetch the sensor data constantly
async function refreshDashboard() {
    try {
        const res = await fetch('/get_data');
        const data = await res.json();
        
        // Update labels on the HTML page
        document.getElementById('m135_val').innerText = data.mq135;
        document.getElementById('m4_val').innerText = data.mq4;
        document.getElementById('temp_val').innerText = data.temp;
        document.getElementById('hum_val').innerText = data.hum;
        document.getElementById('r_val').innerText = data.r;
        document.getElementById('g_val').innerText = data.g;
        document.getElementById('b_val').innerText = data.b;
        document.getElementById('ai_text').innerText = data.ai_analysis;

        // Update Chart
        const time = new Date().toLocaleTimeString().slice(-8);
        chart.data.labels.push(time);
        chart.data.datasets[0].data.push(data.mq135);

        // Keep last 15 points on the graph
        if(chart.data.labels.length > 15) { 
            chart.data.labels.shift(); 
            chart.data.datasets[0].data.shift(); 
        }
        chart.update();
    } catch (err) {
        console.error("Connection failed:", err);
    }
}

// Function to trigger the StepFun API
async function triggerAnalysis() {
    document.getElementById('ai_text').innerText = "Analyzing data with StepFun API...";
    try {
        const res = await fetch('/analyze', { method: 'POST' });
        const result = await res.json();
        document.getElementById('ai_text').innerText = result.ai_analysis;
    } catch (err) {
        document.getElementById('ai_text').innerText = "Error reaching AI.";
    }
}

// Automatically poll the ESP32 data every 5 seconds
setInterval(refreshDashboard, 5000);