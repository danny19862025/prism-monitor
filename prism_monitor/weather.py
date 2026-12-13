# SPDX-License-Identifier: GPL-3.0-only
"""Current weather from Open-Meteo (open-meteo.com): free, no account and no API key.

Only the place name the user types (to find it) and its coordinates (for the forecast) are
sent. Nothing is requested while the weather is switched off. The forecast refreshes every
REFRESH_MINUTES; after a failed request it retries sooner and keeps showing the last result.
"""
import json
import time
from dataclasses import dataclass
from urllib.parse import urlencode

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

GEOCODE_API = 'https://geocoding-api.open-meteo.com/v1/search'
FORECAST_API = 'https://api.open-meteo.com/v1/forecast'
REFRESH_MINUTES = 20
RETRY_MINUTES = 3
TOO_OLD_HOURS = 3        # an older result is no longer shown as current weather

# WMO weather interpretation codes (Open-Meteo 'weather_code') → (description, icon).
CODES = {
    0: ('Clear', 'clear'), 1: ('Mainly clear', 'clear'), 2: ('Partly cloudy', 'partly'), 3: ('Overcast', 'cloud'),
    45: ('Fog', 'fog'), 48: ('Rime fog', 'fog'),
    51: ('Light drizzle', 'rain'), 53: ('Drizzle', 'rain'), 55: ('Heavy drizzle', 'rain'),
    56: ('Freezing drizzle', 'rain'), 57: ('Freezing drizzle', 'rain'),
    61: ('Light rain', 'rain'), 63: ('Rain', 'rain'), 65: ('Heavy rain', 'rain'),
    66: ('Freezing rain', 'rain'), 67: ('Freezing rain', 'rain'),
    71: ('Light snow', 'snow'), 73: ('Snow', 'snow'), 75: ('Heavy snow', 'snow'), 77: ('Snow grains', 'snow'),
    80: ('Showers', 'rain'), 81: ('Showers', 'rain'), 82: ('Heavy showers', 'rain'),
    85: ('Snow showers', 'snow'), 86: ('Snow showers', 'snow'),
    95: ('Thunderstorm', 'storm'), 96: ('Thunderstorm, hail', 'storm'), 99: ('Thunderstorm, hail', 'storm'),
}


@dataclass(frozen=True)
class Weather:
    place: str
    temp: float
    feels: float
    humidity: float
    wind: float
    code: int
    is_day: bool
    high: float
    low: float
    units: str               # 'c' or 'f'
    fetched: float           # time.time() of the answer

    @property
    def description(self):
        return CODES.get(self.code, ('Unknown', 'cloud'))[0]

    @property
    def icon(self):
        icon = CODES.get(self.code, ('', 'cloud'))[1]
        if not self.is_day and icon in ('clear', 'partly'):
            return 'night' if icon == 'clear' else 'night-partly'
        return icon

    @property
    def wind_unit(self):
        return 'mph' if self.units == 'f' else 'km/h'

    def degrees(self, value):
        return f'{value:.0f}°'


def split_query(text):
    """'Sydney, Australia' → ('Sydney', 'australia'): Open-Meteo searches the name only, so the
    part after the comma narrows the matches (country, state or region)."""
    name, _, hint = (text or '').partition(',')
    return name.strip(), hint.strip().casefold()


def parse_geocode(data, query):
    """(label, latitude, longitude) of the best match, or None."""
    results = data.get('results') if isinstance(data, dict) else None
    if not results:
        return None
    _, hint = split_query(query)
    chosen = results[0]
    if hint:
        for result in results:
            fields = [str(result.get(k, '')).casefold() for k in ('country', 'admin1', 'admin2', 'country_code')]
            if any(hint == f or (len(hint) > 2 and hint in f) for f in fields if f):
                chosen = result
                break
    try:
        lat, lon = float(chosen['latitude']), float(chosen['longitude'])
    except (KeyError, TypeError, ValueError):
        return None
    parts = [chosen.get('name'), chosen.get('admin1'), chosen.get('country')]
    label = ', '.join(dict.fromkeys(str(p) for p in parts if p))   # drop repeats like "Singapore, Singapore"
    return label, lat, lon


def parse_forecast(data, place, units, now=None):
    """A Weather from Open-Meteo's answer, or None if it is incomplete."""
    try:
        current, daily = data['current'], data['daily']
        return Weather(place=place, temp=float(current['temperature_2m']),
                       feels=float(current['apparent_temperature']),
                       humidity=float(current['relative_humidity_2m']), wind=float(current['wind_speed_10m']),
                       code=int(current['weather_code']), is_day=bool(current.get('is_day', 1)),
                       high=float(daily['temperature_2m_max'][0]), low=float(daily['temperature_2m_min'][0]),
                       units=units, fetched=time.time() if now is None else now)
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def forecast_url(lat, lon, units):
    query = {'latitude': f'{lat:.4f}', 'longitude': f'{lon:.4f}', 'timezone': 'auto', 'forecast_days': 1,
             'current': 'temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m,is_day',
             'daily': 'temperature_2m_max,temperature_2m_min'}
    if units == 'f':
        query.update(temperature_unit='fahrenheit', wind_speed_unit='mph')
    return f'{FORECAST_API}?{urlencode(query)}'


def geocode_url(text):
    name, _ = split_query(text)
    return f"{GEOCODE_API}?{urlencode({'name': name, 'count': 10, 'language': 'en', 'format': 'json'})}"


def is_current(weather, now=None):
    return weather is not None and (time.time() if now is None else now) - weather.fetched <= TOO_OLD_HOURS * 3600


class WeatherService(QObject):
    """Finds the place once, then refreshes the forecast on a timer while weather is on.

    updated(Weather or None) carries every new result; status(text) describes the last request
    for the Settings window; located() means the place's coordinates were stored in settings.
    """
    updated = Signal(object)
    status = Signal(str)
    located = Signal()

    def __init__(self, settings, version='', parent=None):
        super().__init__(parent)
        self.settings = settings
        self.version = version
        self.net = QNetworkAccessManager(self)
        self.reply = None
        self.weather = None
        self.last_status = ''
        self.timer = QTimer(self, singleShot=True, timeout=self.refresh)

    def _say(self, text):
        self.last_status = text
        self.status.emit(text)

    def apply(self):
        """Call after any weather setting changes."""
        s = self.settings
        if not s['weather_enabled']:
            self.timer.stop()
            self._abort()
            self._say('Weather is off.')
            return
        if not s['weather_place'].strip():
            self.weather = None
            self.updated.emit(None)
            self._say('Type your city and press Find.')
            return
        if s['weather_lat'] is None or s['weather_lon'] is None:
            self._get(geocode_url(s['weather_place']), self._located)
            self._say(f"Looking up {s['weather_place']}…")
            return
        if self.weather is not None and self.weather.units != s['weather_units']:
            self.weather = None
        self.refresh()

    def refresh(self):
        s = self.settings
        if not s['weather_enabled'] or s['weather_lat'] is None:
            return
        self._get(forecast_url(s['weather_lat'], s['weather_lon'], s['weather_units']), self._forecast)

    def _abort(self):
        if self.reply is not None:
            reply, self.reply = self.reply, None
            reply.finished.disconnect()
            reply.abort()
            reply.deleteLater()

    def _get(self, url, handler):
        self._abort()
        request = QNetworkRequest(QUrl(url))
        request.setRawHeader(b'User-Agent', f'PrismMonitor/{self.version}'.encode())
        request.setTransferTimeout(15000)
        reply = self.reply = self.net.get(request)
        reply.finished.connect(lambda: self._done(reply, handler))

    def _done(self, reply, handler):
        if reply is not self.reply:
            return
        self.reply = None
        reply.deleteLater()
        if reply.error() != QNetworkReply.NoError:
            self._failed(f'Weather is unavailable: {reply.errorString()}')
            return
        try:
            data = json.loads(bytes(reply.readAll()).decode('utf-8'))
        except ValueError:
            self._failed('Open-Meteo sent an unreadable answer.')
            return
        handler(data)

    def _failed(self, text):
        self._say(text + (' Showing the last update.' if self.weather else ''))
        self.timer.start(RETRY_MINUTES * 60 * 1000)

    def _located(self, data):
        s = self.settings
        found = parse_geocode(data, s['weather_place'])
        if found is None:
            self._say(f"No place called \"{s['weather_place']}\" was found. Try another spelling, or add the "
                      'country after a comma, like "Perth, Australia".')
            return
        s['weather_label'], s['weather_lat'], s['weather_lon'] = found
        self.located.emit()
        self.refresh()

    def _forecast(self, data):
        s = self.settings
        place = (s['weather_label'] or s['weather_place']).split(',')[0]
        weather = parse_forecast(data, place, s['weather_units'])
        if weather is None:
            self._failed('Open-Meteo sent an incomplete forecast.')
            return
        self.weather = weather
        self.updated.emit(weather)
        self._say(f"{s['weather_label']}: {weather.degrees(weather.temp)} and {weather.description.lower()}, "
                  f"updated {time.strftime('%H:%M')}.")
        self.timer.start(REFRESH_MINUTES * 60 * 1000)

    def stop(self):
        self.timer.stop()
        self._abort()
