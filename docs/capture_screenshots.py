"""Capture live screenshots of MedPulse AI using headless Chrome DevTools Protocol."""

import base64
import json
import subprocess
import time
import urllib.request
from pathlib import Path

import websockets
import asyncio

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT_DIR = Path(__file__).parent / "screenshots"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PAGES = [
    ("01_dashboard.png", "http://127.0.0.1:8011/"),
    ("02_medications.png", "http://127.0.0.1:8011/?tab=medications"),
    ("03_risk_predictor.png", "http://127.0.0.1:8011/?tab=predictor"),
    ("04_ai_assistant.png", "http://127.0.0.1:8011/?tab=assistant&demo=1"),
]


async def capture_all():
    tabs = json.loads(urllib.request.urlopen("http://127.0.0.1:9222/json").read().decode())
    ws_url = tabs[0]["webSocketDebuggerUrl"]

    async with websockets.connect(ws_url, max_size=20 * 1024 * 1024) as ws:
        msg_id = 1

        async def cdp(method, params=None):
            nonlocal msg_id
            cid = msg_id
            msg_id += 1
            await ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
            while True:
                raw = await ws.recv()
                data = json.loads(raw)
                if data.get("id") == cid:
                    return data.get("result", {})

        await cdp("Page.enable")
        await cdp("Emulation.setDeviceMetricsOverride", {
            "width": 1400,
            "height": 920,
            "deviceScaleFactor": 1,
            "mobile": False,
        })

        for filename, url in PAGES:
            await cdp("Page.navigate", {"url": url})
            await asyncio.sleep(3.0)
            res = await cdp("Page.captureScreenshot", {"format": "png"})
            img_bytes = base64.b64decode(res["data"])
            out_path = OUT_DIR / filename
            out_path.write_bytes(img_bytes)
            print(f"Saved {filename} ({len(img_bytes)} bytes)")


def main():
    srv = subprocess.Popen(
        ["python", "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8011"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    chrome = None
    try:
        for _ in range(30):
            try:
                if urllib.request.urlopen("http://127.0.0.1:8011/api/health", timeout=1).status == 200:
                    break
            except Exception:
                time.sleep(0.5)

        user_data = Path(__file__).parent / ".chrome_tmp"
        user_data.mkdir(exist_ok=True)
        chrome = subprocess.Popen(
            [
                CHROME_PATH,
                "--headless=new",
                "--disable-gpu",
                "--remote-debugging-port=9222",
                f"--user-data-dir={user_data}",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(20):
            try:
                urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=1)
                break
            except Exception:
                time.sleep(0.3)

        asyncio.run(capture_all())
    finally:
        if chrome:
            chrome.terminate()
        srv.terminate()


if __name__ == "__main__":
    main()
