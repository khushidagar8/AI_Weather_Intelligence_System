
import tkinter as tk
from tkinter import messagebox
import urllib.request
import urllib.parse
import json
import threading
from datetime import datetime

# ==========================================
# AI WEATHER PREDICTION SYSTEM
# Python 3.13 | Blue Theme
# ==========================================

BG = "#071B35"
CARD = "#102D50"
CARD2 = "#163B63"
BLUE = "#269BFF"
WHITE = "#FFFFFF"
MUTED = "#A9C4DF"
GREEN = "#51D6A5"

BASE_FONT = ("Segoe UI", 11)
TITLE_FONT = ("Segoe UI", 25, "bold")

weather_codes = {
    0: ("Clear Sky", "☀"),
    1: ("Mainly Clear", "🌤"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁"),
    45: ("Fog", "🌫"),
    48: ("Rime Fog", "🌫"),
    51: ("Light Drizzle", "🌦"),
    53: ("Drizzle", "🌦"),
    55: ("Heavy Drizzle", "🌧"),
    61: ("Light Rain", "🌧"),
    63: ("Moderate Rain", "🌧"),
    65: ("Heavy Rain", "🌧"),
    71: ("Light Snow", "❄"),
    73: ("Snow", "❄"),
    75: ("Heavy Snow", "❄"),
    80: ("Rain Showers", "🌦"),
    81: ("Rain Showers", "🌧"),
    82: ("Heavy Showers", "⛈"),
    95: ("Thunderstorm", "⛈"),
    96: ("Thunderstorm & Hail", "⛈"),
    99: ("Heavy Thunderstorm", "⛈")
}


class WeatherApp:

    def __init__(self, root):
        self.root = root
        self.root.title("AI Weather Prediction System")
        self.root.geometry("1100x780")
        self.root.minsize(850, 650)
        self.root.configure(bg=BG)

        self.busy = False
        self.build_interface()

    def build_interface(self):

        # Header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=30, pady=(20, 10))

        tk.Label(
            header,
            text="☁ WEATHER AI",
            font=("Segoe UI", 23, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(side="left")

        tk.Label(
            header,
            text="LIVE WEATHER & FORECAST",
            font=("Segoe UI", 10, "bold"),
            fg=BLUE,
            bg=BG
        ).pack(side="right", pady=10)

        tk.Label(
            self.root,
            text="Weather Intelligence Dashboard",
            font=("Segoe UI", 17, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(anchor="w", padx=32, pady=(5, 15))

        # Search section
        search = tk.Frame(self.root, bg=CARD, padx=15, pady=15)
        search.pack(fill="x", padx=30)

        self.city_entry = tk.Entry(
            search,
            font=("Segoe UI", 13),
            bg="#EAF4FF",
            fg="#102D50",
            relief="flat",
            insertbackground="#102D50"
        )
        self.city_entry.pack(
            side="left", fill="x", expand=True,
            ipady=11, padx=(0, 12)
        )
        self.city_entry.insert(0, "Palwal")

        self.city_entry.bind(
            "<Return>",
            lambda event: self.search_weather()
        )

        self.search_btn = tk.Button(
            search,
            text="SEARCH",
            font=("Segoe UI", 10, "bold"),
            bg=BLUE,
            fg=WHITE,
            activebackground="#1679D2",
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.search_weather,
            padx=18,
            pady=10
        )
        self.search_btn.pack(side="left")

        self.refresh_btn = tk.Button(
            search,
            text="↻",
            font=("Segoe UI", 17, "bold"),
            bg=CARD2,
            fg=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.search_weather,
            padx=12
        )
        self.refresh_btn.pack(side="left", padx=(8, 0))

        # Status
        self.status = tk.Label(
            self.root,
            text="Enter a city to see live weather.",
            font=BASE_FONT,
            fg=MUTED,
            bg=BG
        )
        self.status.pack(anchor="w", padx=33, pady=10)

        # Main weather card
        self.main_card = tk.Frame(
            self.root,
            bg=CARD,
            padx=25,
            pady=20
        )
        self.main_card.pack(fill="x", padx=30, pady=5)

        self.location_label = tk.Label(
            self.main_card,
            text="WEATHER LOCATION",
            font=("Segoe UI", 12, "bold"),
            fg=BLUE,
            bg=CARD
        )
        self.location_label.pack(anchor="w")

        self.date_label = tk.Label(
            self.main_card,
            text="Waiting for weather data...",
            font=("Segoe UI", 10),
            fg=MUTED,
            bg=CARD
        )
        self.date_label.pack(anchor="w", pady=(4, 12))

        main_row = tk.Frame(self.main_card, bg=CARD)
        main_row.pack(fill="x")

        self.icon_label = tk.Label(
            main_row,
            text="🌤",
            font=("Segoe UI Emoji", 55),
            fg=WHITE,
            bg=CARD
        )
        self.icon_label.pack(side="left", padx=(0, 20))

        temp_frame = tk.Frame(main_row, bg=CARD)
        temp_frame.pack(side="left")

        self.temp_label = tk.Label(
            temp_frame,
            text="--°C",
            font=("Segoe UI", 43, "bold"),
            fg=WHITE,
            bg=CARD
        )
        self.temp_label.pack(anchor="w")

        self.condition_label = tk.Label(
            temp_frame,
            text="Weather condition",
            font=("Segoe UI", 13),
            fg=MUTED,
            bg=CARD
        )
        self.condition_label.pack(anchor="w")

        self.feels_label = tk.Label(
            temp_frame,
            text="Feels like: --°C",
            font=BASE_FONT,
            fg=MUTED,
            bg=CARD
        )
        self.feels_label.pack(anchor="w", pady=5)

        # Weather details
        details_title = tk.Label(
            self.root,
            text="WEATHER DETAILS",
            font=("Segoe UI", 14, "bold"),
            fg=WHITE,
            bg=BG
        )
        details_title.pack(anchor="w", padx=32, pady=(17, 8))

        details = tk.Frame(self.root, bg=BG)
        details.pack(fill="x", padx=25)

        self.detail_labels = {}

        detail_items = [
            ("Humidity", "humidity", "%"),
            ("Wind Speed", "wind", " km/h"),
            ("Pressure", "pressure", " hPa"),
            ("Visibility", "visibility", " km"),
            ("Sunrise", "sunrise", ""),
            ("Sunset", "sunset", "")
        ]

        for i, (title, key, unit) in enumerate(detail_items):
            card = tk.Frame(
                details,
                bg=CARD2,
                padx=12,
                pady=12
            )
            card.grid(
                row=i // 3,
                column=i % 3,
                padx=7,
                pady=7,
                sticky="nsew"
            )

            tk.Label(
                card,
                text=title.upper(),
                font=("Segoe UI", 9, "bold"),
                fg=MUTED,
                bg=CARD2
            ).pack(anchor="w")

            value = tk.Label(
                card,
                text="--",
                font=("Segoe UI", 16, "bold"),
                fg=WHITE,
                bg=CARD2
            )
            value.pack(anchor="w", pady=(7, 0))

            self.detail_labels[key] = (value, unit)

        for i in range(3):
            details.columnconfigure(i, weight=1)

        # Forecast section
        forecast_header = tk.Frame(self.root, bg=BG)
        forecast_header.pack(fill="x", padx=32, pady=(18, 8))

        tk.Label(
            forecast_header,
            text="7-DAY FORECAST",
            font=("Segoe UI", 14, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(side="left")

        tk.Label(
            forecast_header,
            text="Daily temperature outlook",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=BG
        ).pack(side="right")

        self.forecast_frame = tk.Frame(self.root, bg=BG)
        self.forecast_frame.pack(
            fill="both", expand=True,
            padx=25, pady=(0, 15)
        )

        self.forecast_message = tk.Label(
            self.forecast_frame,
            text="Your 7-day forecast will appear here.",
            font=BASE_FONT,
            fg=MUTED,
            bg=BG
        )
        self.forecast_message.pack(pady=12)

        # Footer
        tk.Label(
            self.root,
            text="Powered by Open-Meteo Weather API | Python 3.13",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=BG
        ).pack(pady=(0, 12))

    def fetch_json(self, url):
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "AIWeatherDashboard/1.0"}
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))

    def search_weather(self):

        if self.busy:
            return

        city = self.city_entry.get().strip()

        if not city:
            messagebox.showwarning(
                "Missing City",
                "Please enter a city name."
            )
            return

        self.busy = True
        self.search_btn.config(state="disabled")
        self.refresh_btn.config(state="disabled")
        self.status.config(
            text="Searching city and fetching live weather...",
            fg=BLUE
        )

        threading.Thread(
            target=self.get_weather,
            args=(city,),
            daemon=True
        ).start()

    def get_weather(self, city):

        try:
            # Find city coordinates
            geo_url = (
                "https://geocoding-api.open-meteo.com/v1/search?"
                + urllib.parse.urlencode({
                    "name": city,
                    "count": 1,
                    "language": "en",
                    "format": "json"
                })
            )

            geo = self.fetch_json(geo_url)
            results = geo.get("results", [])

            if not results:
                raise ValueError(
                    "City not found. Please check the spelling."
                )

            place = results[0]
            latitude = place["latitude"]
            longitude = place["longitude"]

            city_name = place["name"]
            country = place.get("country", "")

            # Get current weather and seven-day forecast
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,is_day,precipitation,"
                    "weather_code,wind_speed_10m,"
                    "surface_pressure,visibility"
                ),
                "daily": (
                    "weather_code,temperature_2m_max,"
                    "temperature_2m_min,precipitation_probability_max,"
                    "wind_speed_10m_max,sunrise,sunset"
                ),
                "timezone": "auto",
                "forecast_days": 7
            }

            weather_url = (
                "https://api.open-meteo.com/v1/forecast?"
                + urllib.parse.urlencode(params)
            )

            data = self.fetch_json(weather_url)

            self.root.after(
                0,
                lambda: self.display_weather(
                    city_name, country, data
                )
            )

        except Exception as error:
            self.root.after(
                0,
                lambda: self.show_error(str(error))
            )

    def display_weather(self, city, country, data):

        current = data["current"]
        daily = data["daily"]

        code = current["weather_code"]
        description, icon = weather_codes.get(
            code, ("Unknown", "🌤")
        )

        self.location_label.config(
            text=f"{city.upper()}, {country.upper()}"
        )

        self.date_label.config(
            text=f"Local time: {current.get('time', '--')}"
        )

        self.temp_label.config(
            text=f"{current['temperature_2m']:.1f}°C"
        )

        self.icon_label.config(text=icon)

        self.condition_label.config(text=description)

        self.feels_label.config(
            text=(
                f"Feels like: "
                f"{current['apparent_temperature']:.1f}°C"
            )
        )

        values = {
            "humidity": current.get("relative_humidity_2m"),
            "wind": current.get("wind_speed_10m"),
            "pressure": current.get("surface_pressure"),
            "visibility": current.get("visibility"),
            "sunrise": daily["sunrise"][0][-5:],
            "sunset": daily["sunset"][0][-5:]
        }

        for key, value in values.items():

            label, unit = self.detail_labels[key]

            if value is None:
                label.config(text="N/A")
            elif key == "visibility":
                label.config(text=f"{value / 1000:.1f}{unit}")
            elif isinstance(value, (int, float)):
                label.config(text=f"{value}{unit}")
            else:
                label.config(text=str(value))

        self.show_forecast(daily)

        self.status.config(
            text="Live weather successfully updated.",
            fg=GREEN
        )

        self.busy = False
        self.search_btn.config(state="normal")
        self.refresh_btn.config(state="normal")

    def show_forecast(self, daily):

        for widget in self.forecast_frame.winfo_children():
            widget.destroy()

        for i in range(7):

            date = daily["time"][i]
            code = daily["weather_code"][i]

            description, icon = weather_codes.get(
                code, ("Unknown", "🌤")
            )

            maximum = daily["temperature_2m_max"][i]
            minimum = daily["temperature_2m_min"][i]

            rain = daily["precipitation_probability_max"][i]
            wind = daily["wind_speed_10m_max"][i]

            day_name = datetime.strptime(
                date, "%Y-%m-%d"
            ).strftime("%a")

            card = tk.Frame(
                self.forecast_frame,
                bg=CARD,
                padx=5,
                pady=10
            )

            card.grid(
                row=0,
                column=i,
                padx=4,
                sticky="nsew"
            )

            tk.Label(
                card,
                text=day_name,
                font=("Segoe UI", 10, "bold"),
                fg=WHITE,
                bg=CARD
            ).pack(pady=3)

            tk.Label(
                card,
                text=icon,
                font=("Segoe UI Emoji", 21),
                fg=WHITE,
                bg=CARD
            ).pack(pady=5)

            tk.Label(
                card,
                text=f"{maximum:.0f}°",
                font=("Segoe UI", 14, "bold"),
                fg=WHITE,
                bg=CARD
            ).pack()

            tk.Label(
                card,
                text=f"{minimum:.0f}°",
                font=("Segoe UI", 11),
                fg=MUTED,
                bg=CARD
            ).pack()

            tk.Label(
                card,
                text=f"Rain: {rain}%",
                font=("Segoe UI", 9),
                fg=BLUE,
                bg=CARD
            ).pack(pady=(7, 2))

            tk.Label(
                card,
                text=f"Wind: {wind:.0f}",
                font=("Segoe UI", 9),
                fg=MUTED,
                bg=CARD
            ).pack()

            self.forecast_frame.columnconfigure(
                i, weight=1
            )

    def show_error(self, error):

        self.busy = False

        self.search_btn.config(state="normal")
        self.refresh_btn.config(state="normal")

        self.status.config(
            text="Unable to update weather.",
            fg="#FF7777"
        )

        messagebox.showerror(
            "Weather Error",
            error + "\n\nCheck your internet connection and try again."
        )


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()
