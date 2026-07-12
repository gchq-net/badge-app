from .version import Version
import ujson

# Read the neighboring metadata.json file to get the app version
try:
    with open("./metadata.json", "r") as f:
        metadata = ujson.load(f)
        app_version = Version(metadata.get("version", "0.0.0"))
except Exception as e:
    app_version = Version("0.0.0")