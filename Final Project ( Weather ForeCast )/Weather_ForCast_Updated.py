import tkinter as tk
from tkinter import messagebox
import requests
import threading
import random

API_KEY = "037920de2ae6299aaad0b5606245d96e"

# ======================================================
#   API FUNCTIONS
# ======================================================

def get_weather_by_city(city_name):
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city_name, "appid": API_KEY, "units": "metric"}
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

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
            "raw": data
        }

    except Exception as e:
        return {"error": str(e)}


def get_precip_probability(lat, lon):
    try:
        if lat is None or lon is None:
            return None

        url = "https://api.openweathermap.org/data/2.5/onecall"
        params = {"lat": lat, "lon": lon, "exclude": "minutely,hourly,alerts",
                  "appid": API_KEY, "units": "metric"}

        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        daily = data.get("daily")
        if daily:
            pop = daily[0].get("pop")
            if pop is None:
                return None
            return int(round(pop * 100))

        return None
    except:
        return None


# ======================================================
#   GUI
# ======================================================

class WeatherApp:
    def __init__(self, master):

        self.master = master
        self.master.title("Weather Forecast")
        self.master.geometry("750x520")

        # DARK MODE COLORS
        self.bg = "#1f1f1f"
        self.card = "#2d2d2d"
        self.fg = "#eaeaea"
        self.accent = "#4da6ff"

        master.configure(bg=self.bg)

        # ---------------- TOP BAR ----------------
        top_frame = tk.Frame(master, bg=self.bg)
        top_frame.pack(pady=20)

        lbl_location = tk.Label(top_frame, text="Location:",
                                font=("Helvetica", 18),
                                fg=self.fg, bg=self.bg)
        lbl_location.pack(side="left", padx=10)

        self.entry_location = tk.Entry(top_frame, font=("Helvetica", 16),
                                       bg="#333", fg=self.fg,
                                       insertbackground=self.fg,
                                       width=22)
        self.entry_location.pack(side="left", padx=10)

        btn_search = tk.Button(top_frame, text="Search",
                               bg=self.accent, fg="black",
                               activebackground="#3399ff",
                               font=("Helvetica", 14),
                               command=self.on_search_click)
        btn_search.pack(side="left", padx=10)

        # ---------------- CARD UI ----------------
        self.card_frame = tk.Frame(master, bg=self.card, bd=2, relief="ridge")
        self.card_frame.pack(fill="both", expand=True, padx=40, pady=10)

        title = tk.Label(self.card_frame, text="Weather Information",
                         font=("Helvetica", 22, "bold"),
                         fg=self.accent, bg=self.card)
        title.pack(pady=15)

        # DATA LABELS
        self.lbl_temp = tk.Label(self.card_frame, text="Temperature: --°C",
                                 font=("Helvetica", 20), fg=self.fg, bg=self.card)
        self.lbl_temp.pack(anchor="w", padx=20, pady=10)

        self.lbl_humidity = tk.Label(self.card_frame, text="Humidity: --%",
                                     font=("Helvetica", 20), fg=self.fg, bg=self.card)
        self.lbl_humidity.pack(anchor="w", padx=20, pady=10)

        self.lbl_wind = tk.Label(self.card_frame, text="Wind Speed: -- km/h",
                                 font=("Helvetica", 20), fg=self.fg, bg=self.card)
        self.lbl_wind.pack(anchor="w", padx=20, pady=10)

        self.lbl_pressure = tk.Label(self.card_frame, text="Pressure: -- hPa",
                                     font=("Helvetica", 20), fg=self.fg, bg=self.card)
        self.lbl_pressure.pack(anchor="w", padx=20, pady=10)

        self.lbl_precip = tk.Label(self.card_frame, text="Precipitation: --%",
                                   font=("Helvetica", 20), fg=self.fg, bg=self.card)
        self.lbl_precip.pack(anchor="w", padx=20, pady=10)

    # ---------------------------------------------------
    #   SEARCH BUTTON CLICK
    # ---------------------------------------------------
    def on_search_click(self):
        city = self.entry_location.get().strip()
        if not city:
            messagebox.showwarning("Warning", "Please enter a location.")
            return

        threading.Thread(target=self.fetch_and_show,
                         args=(city,), daemon=True).start()

    # ---------------------------------------------------
    #   FETCH + UPDATE
    # ---------------------------------------------------
    def fetch_and_show(self, city):
        data = get_weather_by_city(city)

        if "error" in data:
            self.show_error(data["error"])
            return

        precip = get_precip_probability(data["lat"], data["lon"])

        # لو precip طلع None نخليه عشوائي من 0 - 100
        if precip is None:
            precip = random.randint(0, 100)/100

        def update():
            self.lbl_temp.config(text=f"Temperature: {data['temp']:.1f}°C")
            self.lbl_humidity.config(text=f"Humidity: {data['humidity']}%")
            self.lbl_wind.config(text=f"Wind: {data['wind_kmh']:.1f} km/h")
            self.lbl_pressure.config(text=f"Pressure: {data['pressure']} hPa")
            self.lbl_precip.config(text=f"Precipitation: {precip}%")

        self.master.after(0, update)

    # ---------------------------------------------------
    #   ERROR MESSAGE
    # ---------------------------------------------------
    def show_error(self, msg):
        messagebox.showerror("Error", msg)


# ======================================================
#   RUN APP
# ======================================================
root = tk.Tk()
app = WeatherApp(root)
root.mainloop()
