from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import json

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
API_KEY = "kitkatsingh"

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query, keep_blank_values=True)
        supplied = query.get("key", [""])[0]

        # Existing request format: ?key=kitkatsingh=12345
        prefix = API_KEY + "="
        if not supplied.startswith(prefix):
            self.send_json(400, {"error": "Invalid key format"})
            return

        lookup_value = supplied[len(prefix):]
        if not lookup_value:
            self.send_json(400, {"error": "Missing lookup value"})
            return

        # Search every .json file in /data, in filename order.
        # Add data3.json, data4.json, etc. without changing this code.
        try:
            json_files = sorted(DATA_DIR.glob("*.json"))
            if not json_files:
                self.send_json(500, {"error": "No JSON data files found"})
                return

            for data_file in json_files:
                with data_file.open("r", encoding="utf-8") as file:
                    records = json.load(file)

                if not isinstance(records, list):
                    continue

                for item in records:
                    if isinstance(item, dict) and str(item.get("mobile", "")) == lookup_value:
                        self.send_json(200, item)
                        return

        except (OSError, json.JSONDecodeError):
            self.send_json(500, {"error": "A JSON data file could not be read"})
            return

        self.send_json(404, {"error": "Record not found"})

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
