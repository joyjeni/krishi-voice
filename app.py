"""Start the app:  python app.py   then open http://localhost:8000

No installs and no keys are needed. Settings (all optional, see .env.example):
    PORT      the port to listen on (default 8000)
    HOST      the address to listen on (default 127.0.0.1; Docker sets 0.0.0.0)
    LOG_PAGE  "own" (default) or "all": which conversations the test log at /log may show
"""
import os

from krishi_voice.server import make_server


def main() -> None:
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = make_server(host, port)
    print("Krishi Voice is running. Open http://localhost:%d in Chrome. Press Ctrl+C to stop." % port, flush=True)
    print("Judge mode (how each answer was chosen): http://localhost:%d/?judge=1" % port, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
