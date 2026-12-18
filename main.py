import json
import sys
from datetime import date

from PySide6.QtCore import Property, QObject, QUrl, QUrlQuery, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtQml import QQmlApplicationEngine

# Map of weather codes returned by Open-Meteo to descriptions
WEATHER_CODE_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm: slight or moderate",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

# List of current weather variables to be requested
CURRENT_WEATHER_VARIABLES = (
    "temperature_2m",
    "precipitation",
    "weather_code",
    "relative_humidity_2m",
    "apparent_temperature",
    "wind_speed_10m",
    "wind_gusts_10m",
)

DAILY_WEATHER_VARIABLES = (
    "temperature_2m_max",
    "temperature_2m_min",
    "weather_code",
    "rain_sum",
    "precipitation_probability_max",
)


class WeatherProvider(QObject):
    # Create a signal to be emitted when the weather message changes
    messageChanged = Signal()
    locationNameChanged = Signal()
    weatherDetailsChanged = Signal()
    forecastChanged = Signal()

    def __init__(self):
        super().__init__()
        self._message = "Enter a location to get current weather."
        self._location_name = ""
        self._temperature = ""
        self._weather_description = ""
        self._forecast = []
        self._network = QNetworkAccessManager(self)

    # Make 'message' a Qt Property of type string and specifies the signal that notifies other components when the property changes
    @Property(str, notify=messageChanged)
    def message(self):
        return self._message

    @Property(str, notify=locationNameChanged)
    def locationName(self):
        return self._location_name

    @Property(str, notify=weatherDetailsChanged)
    def temperature(self):
        return self._temperature

    @Property(str, notify=weatherDetailsChanged)
    def weatherDescription(self):
        return self._weather_description

    @Property(list, notify=forecastChanged)
    def forecast(self):
        return self._forecast

    def _set_message(self, message):
        # Only redraw if the message changed
        if self._message != message:
            self._message = message
            self.messageChanged.emit()

    def _get_json(self, url, callback):
        # Keep requests async
        reply = self._network.get(QNetworkRequest(url))
        # 'self._handle_reply(reply, callback)' (qt slot) is called when the signal 'finished' is emitted
        # The lambda returns a function to 'connect' without executing its body
        reply.finished.connect(lambda: self._handle_reply(reply, callback))

    def _handle_reply(self, reply, callback):
        if reply.error() != QNetworkReply.NetworkError.NoError: # If there is an error
            reply.deleteLater() # Schedules the object to be deleted safely by Qt
            self._set_message(f"Unable to fetch weather: {reply.errorString()}")
            return

        try:
            # Convert the reply: QNetworkReply -> QByteArray -> python bytes -> python dictionary (from JSON)
            data = json.loads(bytes(reply.readAll()))
        except (UnicodeDecodeError, json.JSONDecodeError):
            reply.deleteLater()
            self._set_message("Unable to read the response from Open-Meteo.")
            return

        reply.deleteLater()
        callback(data)

    # Turn 'fetchWeather' into a qt slot with a parameter of type string, so it can be invoked from QML
    @Slot(str)
    def fetchWeather(self, location):
        location = location.strip()
        if not location: # Empty input
            self._set_message("Enter a location.")
            return

        self._set_message(f"Looking up {location}...")
        # Open-Meteo's geocoding service converts the user's location input to coordinates
        query = QUrlQuery()
        query.addQueryItem("name", location)
        query.addQueryItem("count", "1")
        query.addQueryItem("language", "en")
        query.addQueryItem("format", "json")
        url = QUrl("https://geocoding-api.open-meteo.com/v1/search")
        url.setQuery(query)
        self._get_json(url, self._on_location_found)

    def _on_location_found(self, data):
        results = data.get("results")
        # 'dict.get' defaults to 'None' if 'results' does not exist
        if not results:
            self._set_message("Location not found.")
            return

        # 'results' is a list of dictionaries, so take the first (and only) item since "count" is "1"
        location = results[0]
        # Pass the coordinates to the forecast request
        query = QUrlQuery()
        query.addQueryItem("latitude", str(location["latitude"]))
        query.addQueryItem("longitude", str(location["longitude"]))
        query.addQueryItem("current", ",".join(CURRENT_WEATHER_VARIABLES))
        query.addQueryItem("daily", ",".join(DAILY_WEATHER_VARIABLES))
        query.addQueryItem("forecast_days", "7")
        query.addQueryItem("timezone", "auto") # For daily weather
        url = QUrl("https://api.open-meteo.com/v1/forecast")
        url.setQuery(query)
        # The lambda saves 'location' and passes it to '_on_weather_found' once the forecast data arrives
        self._get_json(url, lambda data: self._on_weather_found(data, location))

    def _on_weather_found(self, data, location):
        # --------------------- Current Weather ---------------------
        current_weather = data.get("current") or {} # returns '{}' if "current" is falsy
        # Type-check all returned values
        if any(not isinstance(current_weather.get(name), (int, float)) for name in CURRENT_WEATHER_VARIABLES):
            self._set_message("Weather data is unavailable for this location.")
            return

        loc_name = location.get("name", "Selected location")
        if location.get("country"):
            loc_name = f"{loc_name}, {location['country']}"
        # Update displayed location name
        if self._location_name != loc_name:
            self._location_name = loc_name
            self.locationNameChanged.emit()

        # Use the API-provided units so the displayed values match the response
        units = data.get("current_units") or {}
        # Format values into clean strings with units
        def f_value(name):
            # ':g', general format, removes trailing zeros
            value = f"{current_weather[name]:g}"
            unit = units.get(name)
            return f"{value} {unit}" if unit else value

        weather_code = int(current_weather["weather_code"])
        temperature = f_value("temperature_2m")
        weather_description = WEATHER_CODE_DESCRIPTIONS.get(
            weather_code, f"Unknown weather ({weather_code})"
        )
        if self._temperature != temperature or self._weather_description != weather_description:
            self._temperature = temperature
            self._weather_description = weather_description
            self.weatherDetailsChanged.emit()

        self._set_message(
            "\n".join(
                (
                    f'Feels like: {f_value("apparent_temperature")}',
                    f'Precipitation: {f_value("precipitation")}',
                    f'Humidity: {f_value("relative_humidity_2m")}',
                    f'Wind: {f_value("wind_speed_10m")} (Gusts {f_value("wind_gusts_10m")})'
                )
            )
        )

        # --------------------- Daily Weather ---------------------
        daily = data.get("daily") or {}
        # 'time' is a list of dates in "yyyy-mm-dd"
        dates = daily.get("time") or []
        # Lists of values:
        minimums = daily.get("temperature_2m_min") or []
        maximums = daily.get("temperature_2m_max") or []
        weather_codes = daily.get("weather_code") or []
        precipitation_probabilities = daily.get("precipitation_probability_max") or []

        daily_values = (dates, minimums, maximums, weather_codes, precipitation_probabilities)
        if any(not isinstance(values, list) or len(values) != 7 for values in daily_values):
            self._set_message("7-day forecast data is unavailable for this location.")
            return

        daily_units = data.get("daily_units") or {}
        forecast = []
        try:
            for index, date_text in enumerate(dates):
                minimum = minimums[index]
                maximum = maximums[index]
                code = weather_codes[index]
                precipitation_probability = precipitation_probabilities[index]
                if not all(
                    isinstance(value, (int, float))
                    for value in (minimum, maximum, code, precipitation_probability)
                ):
                    raise ValueError("Forecast values must be numeric.")

                forecast_date = date.fromisoformat(date_text)
                weather_code = int(code)
                weather_description = WEATHER_CODE_DESCRIPTIONS.get(
                    weather_code, f"Unknown weather ({weather_code})"
                )
                # 'forecast' is a list containing a dictionary of forecast values for each day
                forecast.append(
                    {
                        "weekday": forecast_date.strftime("%a"), # Convert date to a string with the abbreviated weekday, e.g. "Mon", "Tue", "Wed"
                        "date": forecast_date.strftime("%b %d"), # Abbreviated date, e.g. "Dec 18", "Jan 01", "Feb 16"
                        "minimum": f'{minimum:g} {daily_units.get("temperature_2m_min", "°C")}',
                        "maximum": f'{maximum:g} {daily_units.get("temperature_2m_max", "°C")}',
                        "precipitationProbability": f'{precipitation_probability:g} {daily_units.get("precipitation_probability_max", "%")}',
                        "weatherDescription": weather_description,
                    }
                )
        except (TypeError, ValueError):
            self._set_message("7-day forecast data is unavailable for this location.")
            return

        if self._forecast != forecast:
            self._forecast = forecast
            self.forecastChanged.emit()


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)

    engine = QQmlApplicationEngine()
    weatherProvider = WeatherProvider()
    # Expose the Python 'WeatherProvider' as `weather` in the QML context
    engine.rootContext().setContextProperty("weather", weatherProvider)
    # connect the UI layer's quit function with the app's main quit function, so that both close properly when the user quits the application
    engine.quit.connect(app.quit)
    # load the QML code
    engine.load("qml/main.qml")

    # app.exec() returns the exit code to the calling process in case of errors
    sys.exit(app.exec())
