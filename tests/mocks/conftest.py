from datetime import datetime, timezone
from pathlib import Path
import os
import socket
import subprocess
import threading
import time
import pytest
import requests
import uvicorn
from test_services.service_what_is_today import app
from test_services.service_fake_worldclockapi import create_app


@pytest.fixture(scope="session")
def serve_app():
    running = []

    def start(app):
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(app, log_level="error", access_log=False)
        )
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        running.append((server, thread, sock))
        thread.start()
        deadline = time.monotonic() + 10
        while not server.started:
            if not thread.is_alive() or time.monotonic() > deadline:
                raise RuntimeError("Local FastAPI server failed to start")
            time.sleep(0.02)
        return f"http://127.0.0.1:{port}"

    yield start
    for server, thread, sock in reversed(running):
        server.should_exit = True
        thread.join(timeout=10)
        sock.close()


@pytest.fixture(scope="session")
def holiday_url(serve_app):
    return serve_app(app)


@pytest.fixture(scope="session")
def fake_clock_url(serve_app):
    return serve_app(
        create_app(lambda: datetime(2025, 2, 13, 12, 30, tzinfo=timezone.utc))
    )


@pytest.fixture(scope="session")
def wiremock_url():
    configured = os.getenv("WIREMOCK_URL")
    if configured:
        response = requests.get(configured.rstrip("/") + "/__admin/mappings", timeout=5)
        response.raise_for_status()
        yield configured.rstrip("/")
        return
    jar = os.getenv("WIREMOCK_JAR")
    if not jar or not Path(jar).is_file():
        pytest.fail("Запустите WireMock и задайте WIREMOCK_URL или WIREMOCK_JAR в .env")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(
        [
            os.getenv("JAVA_BIN", "java"),
            "-jar",
            jar,
            "--port",
            str(port),
            "--bind-address",
            "127.0.0.1",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 25
        while True:
            if process.poll() is not None:
                pytest.fail("WireMock terminated before startup; requires Java 17+")
            try:
                response = requests.get(url + "/__admin/mappings", timeout=0.3)
                if response.status_code == 200:
                    break
            except requests.RequestException:
                pass
            if time.monotonic() > deadline:
                pytest.fail("WireMock startup timed out")
            time.sleep(0.1)
        yield url
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


@pytest.fixture
def wiremock_mapping(wiremock_url):
    ids = []

    def create(path, body, status=200):
        response = requests.post(
            wiremock_url + "/__admin/mappings",
            json={
                "request": {"method": "GET", "url": path},
                "response": {
                    "status": status,
                    "jsonBody": body,
                    "headers": {"Content-Type": "application/json"},
                },
            },
            timeout=5,
        )
        assert response.status_code == 201
        ids.append(response.json()["id"])
        return wiremock_url + path

    yield create
    # Never reset someone else's shared WireMock mappings or request journal.
    for mapping_id in ids:
        requests.delete(
            wiremock_url + "/__admin/mappings/" + mapping_id, timeout=5
        ).raise_for_status()
