import os

CONFIG_FILE = os.environ.get("MOCKAPI_CONFIG", "routes.json")
DATABASE_PATH = os.environ.get("MOCKAPI_DB", "mockapi.db")
WEB_PORT = int(os.environ.get("MOCKAPI_PORT", "8787"))
HOST = os.environ.get("MOCKAPI_HOST", "0.0.0.0")
