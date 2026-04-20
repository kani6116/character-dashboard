import json
import os
import subprocess


BASE_TOKEN = "Ruf3bkq8JaHAzGshZ7qcCakSnWg"
TABLE_ID = "tblPVhLsIwSMSY6Y"


def cli_command() -> str:
    appdata = os.environ.get("APPDATA", "")
    candidate = os.path.join(appdata, "npm", "lark-cli.cmd")
    return candidate if os.path.exists(candidate) else "lark-cli"


def parse_record_list(payload: dict) -> list[dict]:
    data = payload["data"]
    fields = data["fields"]
    return [dict(zip(fields, row)) for row in data["data"]]


def run_lark_json(args: list[str]) -> dict:
    completed = subprocess.run([cli_command(), *args], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(completed.stdout)


def fetch_base_rows() -> list[dict]:
    payload = run_lark_json(
        [
            "base",
            "+record-list",
            "--base-token",
            BASE_TOKEN,
            "--table-id",
            TABLE_ID,
            "--offset",
            "0",
            "--limit",
            "200",
            "--as",
            "user",
        ]
    )
    return parse_record_list(payload)
