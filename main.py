import json
import sys

from PySide6.QtCore import Property, QObject, QUrl, QUrlQuery, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtQml import QQmlApplicationEngine


class WeatherProvider(QObject):
    # Create a signal to be emitted when the weather message changes
    messageChanged = Signal()

    def __init__(self):
        super().__init__()
        self._message = "Enter a location to get current weather."
        self._network = QNetworkAccessManager(self)

    # Make 'message' a Qt Property of type string and specifies the signal that notifies other components when the property changes
    @Property(str, notify=messageChanged)
    def message(self):
        return self._message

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
        # Request current temperature and precipitation
        query.addQueryItem("current", "temperature_2m,precipitation")
        url = QUrl("https://api.open-meteo.com/v1/forecast")
        url.setQuery(query)
        # The lambda saves 'location' and passes it to '_on_weather_found' once the forecast data arrives
        self._get_json(url, lambda data: self._on_weather_found(data, location))

    def _on_weather_found(self, data, location):
        current = data.get("current") or {} # returns '{}' if "current" is falsy
        temperature = current.get("temperature_2m")
        precipitation = current.get("precipitation")
        if not isinstance(temperature, (int, float)) or not isinstance(
            precipitation, (int, float)
        ):
            self._set_message("Weather data is unavailable for this location.")
            return

        loc_name = location.get("name", "Selected location")
        if location.get("country"):
            loc_name = f"{loc_name}, {location["country"]}"
        # Use the API-provided units so the displayed values match the response
        units = data.get("current_units") or {}
        temperature_unit = units.get("temperature_2m", "°C")
        precipitation_unit = units.get("precipitation", "mm")
        self._set_message(
            # ':g', general format, removes trailing zeros
            f"{loc_name}: {temperature:g} {temperature_unit}, precipitation {precipitation:g} {precipitation_unit}"
        )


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
