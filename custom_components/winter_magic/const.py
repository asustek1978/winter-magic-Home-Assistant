"""Shared configuration for Winter Magic."""
from datetime import date

DOMAIN = "winter_magic"
VERSION = "1.0.0"
EFFECTS = ("rainbow", "wave", "twinkle", "breathing", "classic", "warm", "static")
DEFAULTS = {
    "enabled": True,
    "garland": True,
    "snow": False,
    "fir": True,
    "desktop": True,
    "mobile": True,
    "seasonal": True,
    "brightness": 70,
    "speed": 35,
    "size": 100,
    "spacing": 100,
    "effect": "rainbow",
    "start_date": "12-01",
    "end_date": "01-15",
}
RANGES = {
    "brightness": (0, 100),
    "speed": (1, 100),
    "size": (50, 150),
    "spacing": (60, 160),
}
SWITCHES = ("enabled", "garland", "snow", "fir", "desktop", "mobile", "seasonal")

def valid_day(value: str) -> bool:
    """Validate a recurring MM-DD date, including February 29."""
    try:
        if len(value) != 5 or value[2] != "-":
            return False
        return date.fromisoformat("2000-" + value).isoformat()[5:] == value
    except (ValueError, TypeError):
        return False

def normalized(options: dict) -> dict:
    """Normalize persisted options; never pass arbitrary data to renderer."""
    result = DEFAULTS.copy()
    for key in SWITCHES:
        if isinstance(options.get(key), bool):
            result[key] = options[key]
    for key, (low, high) in RANGES.items():
        value = options.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if low <= value <= high:
                result[key] = round(value)
    if options.get("effect") in EFFECTS:
        result["effect"] = options["effect"]
    for key in ("start_date", "end_date"):
        if isinstance(options.get(key), str) and valid_day(options[key]):
            result[key] = options[key]
    return result

def season_active(settings: dict, today: date) -> bool:
    """Inclusive endpoints; works for winters spanning New Year."""
    if not settings["enabled"]:
        return False
    if not settings["seasonal"]:
        return True
    current = today.strftime("%m-%d")
    start, end = settings["start_date"], settings["end_date"]
    return start <= current <= end if start <= end else current >= start or current <= end
