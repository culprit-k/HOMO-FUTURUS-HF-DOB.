import threading
import time

import uvicorn


def main():
    try:
        import webview
    except ImportError as exc:
        raise SystemExit(
            "Install desktop dependencies: pip install -r requirements-desktop.txt"
        ) from exc

    server = uvicorn.Server(
        uvicorn.Config(
            "backend.main:app",
            host="127.0.0.1",
            port=8765,
            log_level="warning",
        )
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    for _ in range(60):
        if server.started:
            break
        time.sleep(0.25)

    webview.create_window(
        "HOMO FUTURUS — HF-DOB",
        "http://127.0.0.1:8765",
        width=1440,
        height=960,
        min_size=(900, 650),
    )
    webview.start()
    server.should_exit = True


if __name__ == "__main__":
    main()
