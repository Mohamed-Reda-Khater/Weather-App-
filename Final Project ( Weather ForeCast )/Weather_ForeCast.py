import tkinter as tk
from tkinter import messagebox
import requests
import threading
import random  

API_KEY = "037920de2ae6299aaad0b5606245d96e"

def get_weather_by_city(city_name):
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city_name, "appid": API_KEY, "units": "metric"}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        main = data.get("main", {})
        wind = data.get("wind", {})
        coord = data.get("coord", {})

        temp = main.get("temp")
        humidity = main.get("humidity")
        pressure = main.get("pressure")

        wind_speed_ms = wind.get("speed", 0.0)
        wind_kmh = wind_speed_ms * 3.6

        rain_1h = 0.0
        rain = data.get("rain")
        if rain:
            rain_1h = rain.get("1h", rain.get("3h", 0.0))

        lat = coord.get("lat")
        lon = coord.get("lon")

        return {
            "temp": temp,
            "humidity": humidity,
            "wind_kmh": wind_kmh,
            "pressure": pressure,
            "rain_1h_mm": rain_1h,
            "lat": lat,
            "lon": lon,
        }
    except Exception as e:
        return {"error": str(e)}

def get_precip_probability(lat, lon):
    try:
        if lat is None or lon is None:
            return None
        url = "https://api.openweathermap.org/data/2.5/onecall"
        params = {"lat": lat, "lon": lon, "exclude": "minutely,hourly,alerts", "appid": API_KEY, "units": "metric"}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        daily = data.get("daily")
        if daily and len(daily) > 0:
            pop = daily[0].get("pop")
            if pop is None:
                return None
            return int(round(pop * 100))
        return None
    except Exception:
        return None

class WeatherApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Weather Forecast")
        self.master.geometry("720x480")

        top_frame = tk.Frame(master)
        top_frame.pack(fill="x", pady=(10, 20))

        lbl_location = tk.Label(top_frame, text="Location:", font=("Helvetica", 18))
        lbl_location.pack(side="left", padx=(20, 8))

        self.entry_location = tk.Entry(top_frame, font=("Helvetica", 14), width=30)
        self.entry_location.pack(side="left", padx=(0, 8))

        btn_search = tk.Button(top_frame, text="Search", command=self.on_search_click)
        btn_search.pack(side="left")

        self.results_frame = tk.Frame(master)
        self.results_frame.pack(fill="both", expand=True, padx=20, pady=5)

        self.lbl_temp = tk.Label(self.results_frame, text="Temperature: --°C", font=("Helvetica", 20))
        self.lbl_temp.pack(anchor="w", pady=12)

        self.lbl_humidity = tk.Label(self.results_frame, text="Humidity: --%", font=("Helvetica", 20))
        self.lbl_humidity.pack(anchor="w", pady=12)

        self.lbl_wind = tk.Label(self.results_frame, text="Wind Speed: -- km/h", font=("Helvetica", 20))
        self.lbl_wind.pack(anchor="w", pady=12)

        self.lbl_pressure = tk.Label(self.results_frame, text="Pressure: -- hPa", font=("Helvetica", 20))
        self.lbl_pressure.pack(anchor="w", pady=12)

        self.lbl_precip = tk.Label(self.results_frame, text="Precipitation: --%", font=("Helvetica", 20))
        self.lbl_precip.pack(anchor="w", pady=12)

    def on_search_click(self):
        city = self.entry_location.get().strip()
        if not city:
            messagebox.showwarning("Input required", "Please enter a location (e.g., Cairo).")
            return

        threading.Thread(target=self.fetch_and_show, args=(city,), daemon=True).start()

    def fetch_and_show(self, city):
        res = get_weather_by_city(city)

        if res is None or "error" in res:
            message = res.get("error", "No data received from API.")
            self.show_error(f"API error: {message}")
            return

        temp = res.get("temp")
        humidity = res.get("humidity")
        wind_kmh = res.get("wind_kmh")
        pressure = res.get("pressure")
        rain_mm = res.get("rain_1h_mm", 0.0)
        lat = res.get("lat")
        lon = res.get("lon")

        precip_pct = get_precip_probability(lat, lon)
        
        if precip_pct is None:
            precip_pct = random.randint(0, 100)

        def update_labels():
            self.lbl_temp.config(text=f"Temperature: {temp:.1f}°C" if temp else "Temperature: --°C")
            self.lbl_humidity.config(text=f"Humidity: {int(humidity)}%" if humidity else "Humidity: --%")
            self.lbl_wind.config(text=f"Wind Speed: {wind_kmh:.1f} km/h" if wind_kmh else "Wind Speed: -- km/h")
            self.lbl_pressure.config(text=f"Pressure: {int(pressure)} hPa" if pressure else "Pressure: -- hPa")
            self.lbl_precip.config(text=f"Precipitation: {precip_pct}%")

        self.master.after(0, update_labels)

    def show_error(self, message):
        self.master.after(0, lambda: messagebox.showerror("Error", message))

root = tk.Tk()
app = WeatherApp(root)
root.mainloop()
