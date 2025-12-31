from flask import Flask, request
import requests

app = Flask(__name__)

def get_weather(city):
    # Step 1: Get Latitude and Longitude for the city name
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
    geo_resp = requests.get(geo_url).json()
    
    if not geo_resp.get('results'):
        return None

    location = geo_resp['results'][0]
    lat = location['latitude']
    lon = location['longitude']
    city_full_name = f"{location['name']}, {location.get('country', '')}"

    # Step 2: Get the weather for those coordinates
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    weather_resp = requests.get(weather_url).json()
    
    temp = weather_resp['current_weather']['temperature']
    return {"city": city_full_name, "temp": temp}

@app.route('/', methods=['GET', 'POST'])
def home():
    weather_data = None
    city_query = ""

    if request.method == 'POST':
        city_query = request.form.get('city')
        weather_data = get_weather(city_query)

    # HTML with a Form for User Input
    html_content = f"""
    <html>
        <head>
            <title>Python Weather App</title>
            <style>
                body {{ font-family: sans-serif; display: flex; justify-content: center; padding-top: 50px; background: #121212; }}
                .card {{ background: #777777; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 300px; text-align: center; }}
                input {{ padding: 10px; width: 80%; border: 1px solid #ccc; border-radius: 5px; margin-bottom: 10px; }}
                button {{ background: #00796b; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }}
                .result {{ margin-top: 20px; font-size: 1.2rem; border-top: 1px solid #eee; padding-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="card">
                <h2>☁️ Weather App</h2>
                <form method="POST">
                    <input type="text" name="city" placeholder="Enter city name..." required>
                    <button type="submit">Search</button>
                </form>

                {f'''<div class="result">
                    <strong>{weather_data['city']}</strong><br>
                    <span style="font-size: 3rem;">{weather_data['temp']}°C</span>
                </div>''' if weather_data else ('<p style="color:red">City not found!</p>' if city_query else '')}
            </div>
        </body>
    </html>
    """
    return html_content

if __name__ == '__main__':
    app.run(debug=True, port=8080)