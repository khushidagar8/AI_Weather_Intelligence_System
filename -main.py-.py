
import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
import urllib.parse
import json
import threading
from datetime import datetime, timedelta

# ============================================
# AI WEATHER INTELLIGENCE SYSTEM
# PROFESSIONAL EDITION
# Python 3.13
# ============================================

BG = "#07172D"
PANEL = "#102844"
CARD = "#163858"
BLUE = "#269BFF"
WHITE = "#FFFFFF"
MUTED = "#A9C2DC"
GREEN = "#46D6A0"
RED = "#FF7373"
YELLOW = "#FFD166"

FONT = ("Segoe UI", 10)
TITLE = ("Segoe UI", 24, "bold")

WEATHER = {
    0: ("Clear Sky", "SUN"),
    1: ("Mainly Clear", "SUN"),
    2: ("Partly Cloudy", "CLOUD"),
    3: ("Overcast", "CLOUD"),
    45: ("Fog", "FOG"),
    48: ("Fog", "FOG"),
    51: ("Light Drizzle", "RAIN"),
    53: ("Drizzle", "RAIN"),
    55: ("Heavy Drizzle", "RAIN"),
    61: ("Light Rain", "RAIN"),
    63: ("Moderate Rain", "RAIN"),
    65: ("Heavy Rain", "RAIN"),
    71: ("Light Snow", "SNOW"),
    73: ("Snow", "SNOW"),
    75: ("Heavy Snow", "SNOW"),
    80: ("Rain Showers", "RAIN"),
    81: ("Rain Showers", "RAIN"),
    82: ("Heavy Showers", "RAIN"),
    95: ("Thunderstorm", "STORM"),
    96: ("Thunderstorm", "STORM"),
    99: ("Thunderstorm", "STORM")
}


def api_json(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "WeatherIntelligence/1.0"}
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def build_url(base, params):
    return base + "?" + urllib.parse.urlencode(params)


def weather_info(code):
    return WEATHER.get(code, ("Unknown", "CLOUD"))


def number(value, digits=1):
    if value is None:
        return "N/A"
    return f"{value:.{digits}f}"


class WeatherIntelligence:

    def __init__(self, root):
        self.root = root
        self.root.title("AI Weather Intelligence System")
        self.root.geometry("1180x820")
        self.root.minsize(950, 700)
        self.root.configure(bg=BG)

        self.current_data = None
        self.daily_data = None
        self.hourly_data = None
        self.air_data = None
        self.city_data = None

        self.busy = False
        self.compare_busy = False
        self.history_busy = False

        self.create_style()
        self.create_header()
        self.create_search()
        self.create_tabs()
        self.create_footer()

    # ----------------------------------------
    # STYLE
    # ----------------------------------------

    def create_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background=BG,
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background=PANEL,
            foreground=MUTED,
            padding=(17, 11),
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "TNotebook.Tab",
            background=[("selected", BLUE)],
            foreground=[("selected", WHITE)]
        )

        style.configure(
            "Treeview",
            background=PANEL,
            foreground=WHITE,
            fieldbackground=PANEL,
            rowheight=30,
            font=FONT
        )

        style.configure(
            "Treeview.Heading",
            background=CARD,
            foreground=WHITE,
            font=("Segoe UI", 10, "bold")
        )

    def make_label(self, parent, text, size=10,
                   color=WHITE, bold=False):
        return tk.Label(
            parent,
            text=text,
            bg=parent.cget("bg"),
            fg=color,
            font=("Segoe UI", size, "bold" if bold else "normal")
        )

    def make_card(self, parent):
        return tk.Frame(
            parent,
            bg=CARD,
            padx=14,
            pady=12,
            highlightbackground="#23496C",
            highlightthickness=1
        )

    def create_header(self):

        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=25, pady=(18, 8))

        tk.Label(
            header,
            text="WEATHER AI",
            font=("Segoe UI", 25, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(side="left")

        tk.Label(
            header,
            text="INTELLIGENCE • ANALYTICS • FORECAST",
            font=("Segoe UI", 9, "bold"),
            fg=BLUE,
            bg=BG
        ).pack(side="right", pady=12)

    def create_search(self):

        frame = tk.Frame(self.root, bg=PANEL, padx=14, pady=12)
        frame.pack(fill="x", padx=25, pady=8)

        tk.Label(
            frame,
            text="CITY SEARCH",
            font=("Segoe UI", 10, "bold"),
            bg=PANEL,
            fg=MUTED
        ).pack(side="left", padx=(0, 12))

        self.city_entry = tk.Entry(
            frame,
            font=("Segoe UI", 12),
            bg="#EAF4FF",
            fg="#102844",
            relief="flat",
            width=24
        )
        self.city_entry.pack(
            side="left", ipady=8, padx=5
        )
        self.city_entry.insert(0, "Palwal")
        self.city_entry.bind(
            "<Return>", lambda e: self.search_weather()
        )

        self.search_button = tk.Button(
            frame,
            text="SEARCH WEATHER",
            bg=BLUE,
            fg=WHITE,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=14,
            pady=9,
            command=self.search_weather,
            cursor="hand2"
        )
        self.search_button.pack(side="left", padx=7)

        self.refresh_button = tk.Button(
            frame,
            text="REFRESH",
            bg=CARD,
            fg=WHITE,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=13,
            pady=9,
            command=self.search_weather,
            cursor="hand2"
        )
        self.refresh_button.pack(side="left")

        self.status = tk.Label(
            frame,
            text="Ready",
            bg=PANEL,
            fg=GREEN,
            font=("Segoe UI", 9)
        )
        self.status.pack(side="right", padx=5)

    # ----------------------------------------
    # TABS
    # ----------------------------------------

    def create_tabs(self):

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(
            fill="both", expand=True,
            padx=25, pady=10
        )

        self.dashboard = tk.Frame(self.tabs, bg=BG)
        self.analytics = tk.Frame(self.tabs, bg=BG)
        self.air = tk.Frame(self.tabs, bg=BG)
        self.comparison = tk.Frame(self.tabs, bg=BG)
        self.history = tk.Frame(self.tabs, bg=BG)

        self.tabs.add(self.dashboard, text="Dashboard")
        self.tabs.add(self.analytics, text="Analytics")
        self.tabs.add(self.air, text="Air Quality")
        self.tabs.add(self.comparison, text="Compare Cities")
        self.tabs.add(self.history, text="History")

        self.build_dashboard()
        self.build_analytics()
        self.build_air()
        self.build_comparison()
        self.build_history()

    # ----------------------------------------
    # DASHBOARD
    # ----------------------------------------

    def build_dashboard(self):

        title = tk.Label(
            self.dashboard,
            text="LIVE WEATHER OVERVIEW",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 15, "bold")
        )
        title.pack(anchor="w", padx=12, pady=12)

        self.main_card = tk.Frame(
            self.dashboard,
            bg=PANEL,
            padx=22, pady=20
        )
        self.main_card.pack(fill="x", padx=10)

        self.location = tk.Label(
            self.main_card,
            text="Search a city to begin",
            bg=PANEL, fg=BLUE,
            font=("Segoe UI", 17, "bold")
        )
        self.location.pack(anchor="w")

        self.local_time = tk.Label(
            self.main_card,
            text="Live weather information",
            bg=PANEL, fg=MUTED,
            font=FONT
        )
        self.local_time.pack(anchor="w", pady=5)

        self.temperature = tk.Label(
            self.main_card,
            text="--°C",
            bg=PANEL, fg=WHITE,
            font=("Segoe UI", 48, "bold")
        )
        self.temperature.pack(anchor="w", pady=(8, 0))

        self.condition = tk.Label(
            self.main_card,
            text="Waiting for weather data",
            bg=PANEL, fg=MUTED,
            font=("Segoe UI", 14)
        )
        self.condition.pack(anchor="w")

        self.feels = tk.Label(
            self.main_card,
            text="Feels like: --°C",
            bg=PANEL, fg=MUTED,
            font=FONT
        )
        self.feels.pack(anchor="w", pady=5)

        self.metrics_frame = tk.Frame(self.dashboard, bg=BG)
        self.metrics_frame.pack(fill="x", padx=5, pady=12)

        self.metric_values = {}

        metrics = [
            ("Humidity", "humidity", "%"),
            ("Wind Speed", "wind", " km/h"),
            ("Pressure", "pressure", " hPa"),
            ("Visibility", "visibility", " km"),
            ("UV Index", "uv", ""),
            ("Precipitation", "rain", " mm")
        ]

        for i, (name, key, unit) in enumerate(metrics):

            card = self.make_card(self.metrics_frame)
            card.grid(
                row=i // 3, column=i % 3,
                padx=6, pady=6, sticky="nsew"
            )

            self.make_label(
                card, name.upper(), 9, MUTED, True
            ).pack(anchor="w")

            value = self.make_label(
                card, "--" + unit, 19, WHITE, True
            )
            value.pack(anchor="w", pady=6)

            self.metric_values[key] = (value, unit)

        for i in range(3):
            self.metrics_frame.columnconfigure(i, weight=1)

        self.make_label(
            self.dashboard,
            "7-DAY WEATHER FORECAST",
            14, WHITE, True
        ).pack(anchor="w", padx=12, pady=10)

        self.forecast_frame = tk.Frame(self.dashboard, bg=BG)
        self.forecast_frame.pack(fill="x", padx=5)

        self.alert_card = self.make_card(self.dashboard)
        self.alert_card.pack(fill="x", padx=10, pady=12)

        self.make_label(
            self.alert_card,
            "WEATHER ALERTS",
            12, YELLOW, True
        ).pack(anchor="w")

        self.alert_text = tk.Label(
            self.alert_card,
            text="Weather alerts will appear here.",
            bg=CARD, fg=WHITE,
            font=FONT,
            justify="left",
            wraplength=900
        )
        self.alert_text.pack(anchor="w", pady=8)

        self.ai_card = self.make_card(self.dashboard)
        self.ai_card.pack(fill="x", padx=10, pady=5)

        self.make_label(
            self.ai_card,
            "AI WEATHER ANALYST",
            12, GREEN, True
        ).pack(anchor="w")

        self.ai_text = tk.Label(
            self.ai_card,
            text="AI analysis will appear here.",
            bg=CARD, fg=WHITE,
            font=FONT,
            justify="left",
            wraplength=900
        )
        self.ai_text.pack(anchor="w", pady=8)

    # ----------------------------------------
    # ANALYTICS
    # ----------------------------------------

    def build_analytics(self):

        tk.Label(
            self.analytics,
            text="WEATHER ANALYTICS",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=15, pady=15)

        self.chart = tk.Canvas(
            self.analytics,
            bg=PANEL,
            height=320,
            highlightthickness=0
        )
        self.chart.pack(fill="x", padx=15, pady=10)

        self.analytics_summary = tk.Label(
            self.analytics,
            text="Search a city to view temperature analytics.",
            bg=BG, fg=MUTED,
            font=FONT,
            justify="left"
        )
        self.analytics_summary.pack(anchor="w", padx=20, pady=10)

        tk.Label(
            self.analytics,
            text="The chart displays daily maximum and minimum temperatures.",
            bg=BG, fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=20)

    def draw_chart(self):

        self.chart.delete("all")

        if not self.daily_data:
            return

        width = max(self.chart.winfo_width(), 650)
        height = 320

        maximum = self.daily_data["temperature_2m_max"]
        minimum = self.daily_data["temperature_2m_min"]
        dates = self.daily_data["time"]

        values = maximum + minimum
        low = min(values) - 5
        high = max(values) + 5

        if high == low:
            high += 1

        left, right = 55, width - 25
        top, bottom = 35, height - 45

        def y_position(value):
            return bottom - (
                (value - low) / (high - low)
            ) * (bottom - top)

        for i in range(5):
            y = top + i * (bottom - top) / 4

            self.chart.create_line(
                left, y, right, y,
                fill="#294766"
            )

            temp = high - i * (high - low) / 4

            self.chart.create_text(
                30, y,
                text=f"{temp:.0f}°",
                fill=MUTED,
                font=FONT
            )

        self.chart.create_text(
            left, 14,
            text="TEMPERATURE (°C)",
            fill=BLUE,
            anchor="w",
            font=("Segoe UI", 10, "bold")
        )

        points_max = []
        points_min = []

        for i in range(len(dates)):

            x = left + i * (right - left) / max(
                len(dates) - 1, 1
            )

            points_max.extend([x, y_position(maximum[i])])
            points_min.extend([x, y_position(minimum[i])])

            self.chart.create_text(
                x, bottom + 18,
                text=datetime.strptime(
                    dates[i], "%Y-%m-%d"
                ).strftime("%a"),
                fill=MUTED,
                font=("Segoe UI", 8)
            )

        if len(points_max) >= 4:
            self.chart.create_line(
                *points_max,
                fill="#36A9FF",
                width=3,
                smooth=True
            )

            self.chart.create_line(
                *points_min,
                fill="#4BD6A5",
                width=3,
                smooth=True
            )

        self.chart.create_text(
            width - 170, 15,
            text="● Maximum",
            fill="#36A9FF",
            font=FONT
        )

        self.chart.create_text(
            width - 70, 15,
            text="● Minimum",
            fill="#4BD6A5",
            font=FONT
        )

        self.analytics_summary.config(
            text=(
                f"Average maximum: "
                f"{sum(maximum)/len(maximum):.1f}°C\n"
                f"Average minimum: "
                f"{sum(minimum)/len(minimum):.1f}°C\n"
                f"Highest forecast temperature: "
                f"{max(maximum):.1f}°C"
            )
        )

    # ----------------------------------------
    # AIR QUALITY
    # ----------------------------------------

    def build_air(self):

        tk.Label(
            self.air,
            text="AIR QUALITY INTELLIGENCE",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=15, pady=15)

        self.aqi_main = tk.Label(
            self.air,
            text="AQI: --",
            bg=PANEL, fg=BLUE,
            font=("Segoe UI", 28, "bold"),
            padx=25, pady=25
        )
        self.aqi_main.pack(fill="x", padx=15, pady=10)

        self.aqi_condition = tk.Label(
            self.air,
            text="Waiting for air quality data",
            bg=BG, fg=MUTED,
            font=("Segoe UI", 14)
        )
        self.aqi_condition.pack(anchor="w", padx=20, pady=10)

        self.aqi_values = {}

        for name in [
            "PM2.5", "PM10", "Nitrogen Dioxide",
            "Ozone", "Carbon Monoxide", "UV Index"
        ]:

            card = self.make_card(self.air)
            card.pack(fill="x", padx=15, pady=5)

            row = tk.Frame(card, bg=CARD)
            row.pack(fill="x")

            tk.Label(
                row, text=name,
                bg=CARD, fg=WHITE,
                font=("Segoe UI", 11, "bold")
            ).pack(side="left")

            value = tk.Label(
                row, text="--",
                bg=CARD, fg=BLUE,
                font=("Segoe UI", 13, "bold")
            )
            value.pack(side="right")

            self.aqi_values[name] = value

        tk.Label(
            self.air,
            text="Air quality values are informational and may be delayed.",
            bg=BG, fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=18, pady=10)

    # ----------------------------------------
    # CITY COMPARISON
    # ----------------------------------------

    def build_comparison(self):

        tk.Label(
            self.comparison,
            text="COMPARE TWO CITIES",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=15, pady=15)

        box = tk.Frame(
            self.comparison,
            bg=PANEL,
            padx=15, pady=15
        )
        box.pack(fill="x", padx=15)

        self.city_one = tk.Entry(
            box, font=FONT, width=22
        )
        self.city_one.pack(
            side="left", padx=7, ipady=8
        )
        self.city_one.insert(0, "Delhi")

        self.city_two = tk.Entry(
            box, font=FONT, width=22
        )
        self.city_two.pack(
            side="left", padx=7, ipady=8
        )
        self.city_two.insert(0, "Mumbai")

        self.compare_button = tk.Button(
            box,
            text="COMPARE",
            bg=BLUE, fg=WHITE,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=15, pady=9,
            command=self.compare_cities
        )
        self.compare_button.pack(side="left", padx=8)

        self.compare_result = tk.Label(
            self.comparison,
            text="Enter two city names and click COMPARE.",
            bg=BG, fg=MUTED,
            font=("Segoe UI", 12),
            justify="left",
            anchor="nw"
        )
        self.compare_result.pack(
            fill="both", expand=True,
            padx=20, pady=25
        )

    # ----------------------------------------
    # HISTORICAL WEATHER
    # ----------------------------------------

    def build_history(self):

        tk.Label(
            self.history,
            text="HISTORICAL WEATHER ANALYSIS",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=15, pady=15)

        tk.Label(
            self.history,
            text="View the previous 7 days of weather data.",
            bg=BG, fg=MUTED,
            font=FONT
        ).pack(anchor="w", padx=17)

        self.history_button = tk.Button(
            self.history,
            text="LOAD HISTORICAL DATA",
            bg=BLUE, fg=WHITE,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=18, pady=10,
            command=self.load_history
        )
        self.history_button.pack(
            anchor="w", padx=15, pady=15
        )

        self.history_result = tk.Label(
            self.history,
            text="Historical results will appear here.",
            bg=BG, fg=WHITE,
            font=FONT,
            justify="left",
            anchor="nw"
        )
        self.history_result.pack(
            fill="both", expand=True,
            padx=18, pady=15
        )

    # ----------------------------------------
    # API: CITY SEARCH
    # ----------------------------------------

    def get_city(self, name):

        url = build_url(
            "https://geocoding-api.open-meteo.com/v1/search",
            {
                "name": name,
                "count": 1,
                "language": "en",
                "format": "json"
            }
        )

        data = api_json(url)
        results = data.get("results", [])

        if not results:
            raise ValueError("City not found: " + name)

        return results[0]

    def fetch_weather(self, place):

        params = {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": (
                "temperature_2m,relative_humidity_2m,"
                "apparent_temperature,is_day,precipitation,"
                "weather_code,wind_speed_10m,"
                "surface_pressure,visibility"
            ),
            "hourly": (
                "temperature_2m,relative_humidity_2m,"
                "precipitation_probability,weather_code"
            ),
            "daily": (
                "weather_code,temperature_2m_max,"
                "temperature_2m_min,"
                "precipitation_probability_max,"
                "wind_speed_10m_max,sunrise,sunset,"
                "uv_index_max"
            ),
            "timezone": "auto",
            "forecast_days": 7
        }

        return api_json(
            build_url(
                "https://api.open-meteo.com/v1/forecast",
                params
            )
        )

    def fetch_air(self, place):

        params = {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": (
                "european_aqi,pm2_5,pm10,"
                "nitrogen_dioxide,ozone,carbon_monoxide"
            ),
            "timezone": "auto"
        }

        return api_json(
            build_url(
                "https://air-quality-api.open-meteo.com/v1/air-quality",
                params
            )
        )

    # ----------------------------------------
    # MAIN SEARCH
    # ----------------------------------------

    def search_weather(self):

        if self.busy:
            return

        city = self.city_entry.get().strip()

        if not city:
            messagebox.showwarning(
                "City Required",
                "Please enter a city name."
            )
            return

        self.busy = True
        self.search_button.config(state="disabled")
        self.refresh_button.config(state="disabled")
        self.status.config(text="Loading weather...", fg=BLUE)

        threading.Thread(
            target=self.weather_worker,
            args=(city,),
            daemon=True
        ).start()

    def weather_worker(self, city):

        try:
            place = self.get_city(city)
            weather = self.fetch_weather(place)

            try:
                air = self.fetch_air(place)
            except Exception:
                air = None

            self.root.after(
                0,
                lambda: self.update_dashboard(
                    place, weather, air
                )
            )

        except Exception as error:

            msg = str(error)

            self.root.after(
                0,
                lambda: self.search_error(msg)
            )

    def search_error(self, error):

        self.busy = False
        self.search_button.config(state="normal")
        self.refresh_button.config(state="normal")
        self.status.config(text="Weather unavailable", fg=RED)

        messagebox.showerror(
            "Weather Error",
            error + "\nCheck internet and try again."
        )

    # ----------------------------------------
    # DISPLAY WEATHER
    # ----------------------------------------

    def update_dashboard(self, place, data, air):

        self.busy = False
        self.search_button.config(state="normal")
        self.refresh_button.config(state="normal")

        self.city_data = place
        self.current_data = data["current"]
        self.daily_data = data["daily"]
        self.hourly_data = data["hourly"]
        self.air_data = air

        current = self.current_data
        daily = self.daily_data

        city = place["name"]
        country = place.get("country", "")

        description, symbol = weather_info(
            current["weather_code"]
        )

        self.location.config(
            text=f"{city}, {country}"
        )

        self.local_time.config(
            text="Local time: " + current["time"]
        )

        self.temperature.config(
            text=f"{current['temperature_2m']:.1f}°C"
        )

        self.condition.config(
            text=description
        )

        self.feels.config(
            text=(
                "Feels like: "
                + number(current["apparent_temperature"])
                + "°C"
            )
        )

        metrics = {
            "humidity": current.get("relative_humidity_2m"),
            "wind": current.get("wind_speed_10m"),
            "pressure": current.get("surface_pressure"),
            "visibility": current.get("visibility"),
            "uv": daily.get("uv_index_max", [None])[0],
            "rain": current.get("precipitation")
        }

        for key, value in metrics.items():

            label, unit = self.metric_values[key]

            if key == "visibility" and value is not None:
                value = value / 1000

            label.config(
                text=number(value) + unit
            )

        self.display_forecast()
        self.generate_alerts()
        self.generate_ai_analysis()
        self.update_air()
        self.draw_chart()

        self.status.config(
            text="LIVE DATA UPDATED",
            fg=GREEN
        )

    # ----------------------------------------
    # FORECAST
    # ----------------------------------------

    def display_forecast(self):

        for widget in self.forecast_frame.winfo_children():
            widget.destroy()

        daily = self.daily_data

        for i in range(len(daily["time"])):

            date = datetime.strptime(
                daily["time"][i], "%Y-%m-%d"
            )

            name = date.strftime("%a")

            maximum = daily["temperature_2m_max"][i]
            minimum = daily["temperature_2m_min"][i]

            rain = daily["precipitation_probability_max"][i]
            code = daily["weather_code"][i]

            description, symbol = weather_info(code)

            card = self.make_card(self.forecast_frame)

            card.grid(
                row=0, column=i,
                padx=4, pady=5, sticky="nsew"
            )

            tk.Label(
                card, text=name,
                bg=CARD, fg=WHITE,
                font=("Segoe UI", 10, "bold")
            ).pack(pady=4)

            tk.Label(
                card, text=symbol,
                bg=CARD, fg=BLUE,
                font=("Segoe UI", 13, "bold")
            ).pack(pady=5)

            tk.Label(
                card, text=f"{maximum:.0f}° / {minimum:.0f}°",
                bg=CARD, fg=WHITE,
                font=("Segoe UI", 11, "bold")
            ).pack()

            tk.Label(
                card, text=f"Rain {rain}%",
                bg=CARD, fg=MUTED,
                font=("Segoe UI", 8)
            ).pack(pady=4)

            tk.Label(
                card, text=description,
                bg=CARD, fg=BLUE,
                font=("Segoe UI", 8),
                wraplength=100
            ).pack()

            self.forecast_frame.columnconfigure(
                i, weight=1
            )

    # ----------------------------------------
    # WEATHER ALERTS
    # ----------------------------------------

    def generate_alerts(self):

        current = self.current_data
        daily = self.daily_data

        alerts = []

        if current["temperature_2m"] >= 38:
            alerts.append(
                "High temperature: Stay hydrated and avoid "
                "prolonged exposure to heat."
            )

        if current["temperature_2m"] <= 5:
            alerts.append(
                "Low temperature: Wear suitable warm clothing."
            )

        if current["wind_speed_10m"] >= 40:
            alerts.append(
                "Strong wind: Take care in exposed outdoor areas."
            )

        if daily["precipitation_probability_max"][0] >= 70:
            alerts.append(
                "High rain probability: Carry an umbrella."
            )

        if current["weather_code"] >= 95:
            alerts.append(
                "Thunderstorm conditions: Check official local "
                "weather advisories."
            )

        if not alerts:
            alerts.append(
                "No threshold-based weather alerts detected. "
                "Continue checking local official advisories."
            )

        self.alert_text.config(
            text="\n".join("• " + item for item in alerts)
        )

    # ----------------------------------------
    # RULE-BASED AI ANALYST
    # ----------------------------------------

    def generate_ai_analysis(self):

        current = self.current_data
        daily = self.daily_data

        temp = current["temperature_2m"]
        humidity = current["relative_humidity_2m"]
        wind = current["wind_speed_10m"]
        rain = daily["precipitation_probability_max"][0]

        messages = []

        if temp >= 35:
            messages.append(
                "Temperature is high. Stay hydrated and "
                "take breaks in cooler places."
            )
        elif temp <= 10:
            messages.append(
                "Temperature is low. Consider warm clothing."
            )
        else:
            messages.append(
                "Temperature is within a moderate range."
            )

        if humidity >= 75:
            messages.append(
                "Humidity is high, so conditions may feel muggy."
            )
        elif humidity <= 30:
            messages.append(
                "Humidity is low. Consider keeping drinking "
                "water available."
            )

        if rain >= 60:
            messages.append(
                "Rain probability is elevated. Plan outdoor "
                "activities accordingly."
            )

        if wind >= 30:
            messages.append(
                "Wind is relatively strong. Use caution outdoors."
            )

        if not messages:
            messages.append(
                "Current conditions appear relatively stable."
            )

        messages.append(
            "This is automated guidance, not a medical or "
            "official weather warning."
        )

        self.ai_text.config(
            text="\n".join("• " + item for item in messages)
        )

    # ----------------------------------------
    # AIR QUALITY DISPLAY
    # ----------------------------------------

    def update_air(self):

        if not self.air_data:
            self.aqi_main.config(text="AQI: Unavailable")
            self.aqi_condition.config(
                text="Air quality service unavailable."
            )

            for label in self.aqi_values.values():
                label.config(text="N/A")

            return

        current = self.air_data.get("current", {})

        aqi = current.get("european_aqi")

        self.aqi_main.config(
            text="European AQI: " + number(aqi, 0)
        )

        if aqi is None:
            category = "Unavailable"
        elif aqi <= 20:
            category = "Good"
        elif aqi <= 40:
            category = "Fair"
        elif aqi <= 60:
            category = "Moderate"
        elif aqi <= 80:
            category = "Poor"
        elif aqi <= 100:
            category = "Very Poor"
        else:
            category = "Extremely Poor"

        self.aqi_condition.config(
            text="Air quality category: " + category
        )

        values = {
            "PM2.5": "pm2_5",
            "PM10": "pm10",
            "Nitrogen Dioxide": "nitrogen_dioxide",
            "Ozone": "ozone",
            "Carbon Monoxide": "carbon_monoxide"
        }

        for name, key in values.items():
            self.aqi_values[name].config(
                text=number(current.get(key)) + " µg/m³"
            )

        uv = (
            self.daily_data["uv_index_max"][0]
            if self.daily_data else None
        )

        self.aqi_values["UV Index"].config(
            text=number(uv)
        )

    # ----------------------------------------
    # CITY COMPARISON
    # ----------------------------------------

    def compare_cities(self):

        if self.compare_busy:
            return

        first = self.city_one.get().strip()
        second = self.city_two.get().strip()

        if not first or not second:
            messagebox.showwarning(
                "City Required",
                "Enter both city names."
            )
            return

        self.compare_busy = True
        self.compare_button.config(state="disabled")

        self.compare_result.config(
            text="Comparing weather data..."
        )

        threading.Thread(
            target=self.compare_worker,
            args=(first, second),
            daemon=True
        ).start()

    def compare_worker(self, first, second):

        try:
            results = []

            for name in [first, second]:

                place = self.get_city(name)
                data = self.fetch_weather(place)

                current = data["current"]

                results.append({
                    "city": place["name"],
                    "country": place.get("country", ""),
                    "temp": current["temperature_2m"],
                    "humidity": current["relative_humidity_2m"],
                    "wind": current["wind_speed_10m"],
                    "condition": weather_info(
                        current["weather_code"]
                    )[0]
                })

            self.root.after(
                0,
                lambda: self.show_comparison(results)
            )

        except Exception as error:

            msg = str(error)

            self.root.after(
                0,
                lambda: self.compare_error(msg)
            )

    def show_comparison(self, results):

        self.compare_busy = False
        self.compare_button.config(state="normal")

        output = []

        for item in results:

            output.append(
                f"\n{item['city']}, {item['country']}\n"
                f"Temperature: {item['temp']}°C\n"
                f"Condition: {item['condition']}\n"
                f"Humidity: {item['humidity']}%\n"
                f"Wind: {item['wind']} km/h\n"
            )

        difference = abs(
            results[0]["temp"] - results[1]["temp"]
        )

        output.append(
            f"\nTemperature difference: {difference:.1f}°C"
        )

        self.compare_result.config(
            text="\n".join(output),
            fg=WHITE
        )

    def compare_error(self, error):

        self.compare_busy = False
        self.compare_button.config(state="normal")

        self.compare_result.config(
            text="Comparison failed: " + error,
            fg=RED
        )

    # ----------------------------------------
    # HISTORICAL DATA
    # ----------------------------------------

    def load_history(self):

        if not self.city_data:
            messagebox.showwarning(
                "Weather Required",
                "Search a city on the Dashboard first."
            )
            return

        if self.history_busy:
            return

        self.history_busy = True
        self.history_button.config(state="disabled")

        self.history_result.config(
            text="Loading historical weather..."
        )

        threading.Thread(
            target=self.history_worker,
            daemon=True
        ).start()

    def history_worker(self):

        try:
            place = self.city_data

            end = datetime.now().date() - timedelta(days=2)
            start = end - timedelta(days=6)

            params = {
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "start_date": start.isoformat(),
                "end_date": end.isoformat(),
                "daily": (
                    "temperature_2m_max,"
                    "temperature_2m_min,precipitation_sum"
                ),
                "timezone": "auto"
            }

            data = api_json(
                build_url(
                    "https://archive-api.open-meteo.com/v1/archive",
                    params
                )
            )

            self.root.after(
                0,
                lambda: self.show_history(data)
            )

        except Exception as error:

            msg = str(error)

            self.root.after(
                0,
                lambda: self.history_error(msg)
            )

    def show_history(self, data):

        self.history_busy = False
        self.history_button.config(state="normal")

        daily = data["daily"]

        output = [
            "PREVIOUS 7 DAYS WEATHER",
            "--------------------------------"
        ]

        for i, date in enumerate(daily["time"]):

            maximum = daily["temperature_2m_max"][i]
            minimum = daily["temperature_2m_min"][i]
            rain = daily["precipitation_sum"][i]

            output.append(
                f"{date} | Max: {maximum}°C | "
                f"Min: {minimum}°C | Rain: {rain} mm"
            )

        self.history_result.config(
            text="\n".join(output),
            fg=WHITE
        )

    def history_error(self, error):

        self.history_busy = False
        self.history_button.config(state="normal")

        self.history_result.config(
            text="Historical data unavailable: " + error,
            fg=RED
        )

    # ----------------------------------------
    # FOOTER
    # ----------------------------------------

    def create_footer(self):

        footer = tk.Label(
            self.root,
            text=(
                "AI WEATHER INTELLIGENCE SYSTEM | "
                "Python 3.13 | Powered by Open-Meteo"
            ),
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 9)
        )

        footer.pack(pady=(0, 12))


# ============================================
# APPLICATION START
# ============================================

if __name__ == "__main__":

    root = tk.Tk()
    app = WeatherIntelligence(root)
    root.mainloop()
