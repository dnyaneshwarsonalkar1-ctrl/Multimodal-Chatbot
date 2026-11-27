import os
import sys
import uvicorn
import webbrowser
import threading
import time

def open_browser(url: str):
    time.sleep(1.5)
    try:
        webbrowser.open(url)
    except Exception:
        pass

if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8000
    url = f"http://{host}:{port}"

    print("=" * 65)
    print("  🚀 STARTING NOVA AI – COMPLETE MULTIMODAL ASSISTANT")
    print("=" * 65)
    print(f"  • Web App URL:      {url}")
    print(f"  • Interactive Docs: {url}/docs")
    print(f"  • Architecture:     Multimodal Vision + SSE Streaming + ML + Web Search")
    print("=" * 65)

    # Launch browser in separate background thread
    threading.Thread(target=open_browser, args=(url,), daemon=True).start()

    # Start FastAPI Uvicorn Server
    uvicorn.run("backend.app.main:app", host=host, port=port, reload=False)
