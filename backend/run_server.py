import os
from pathlib import Path
import socket
import sys
from threading import Thread


def run_server():
    import uvicorn
    from app.main import app

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        print(f"DESKTOP_PORT={listener.getsockname()[1]}", flush=True)
        if os.environ.get("REACTION_TIMESTAMPS_TOKEN"):
            # The desktop process keeps stdin open for the life of the app.
            Thread(target=exit_when_parent_closes, daemon=True).start()
        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            proxy_headers=False,
            http="h11",
            ws="none",
            loop="asyncio",
            timeout_graceful_shutdown=2,
        )
        uvicorn.Server(config).run(sockets=[listener])


def exit_when_parent_closes():
    sys.stdin.buffer.read()
    os._exit(0)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--audfprint"]:
        sys.path.insert(0, str(Path(__file__).resolve().parent / "audio-test" / "audfprint"))
        import audfprint

        audfprint.main(sys.argv[1:])
    else:
        run_server()
