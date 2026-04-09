"""
Flask web app — API key is set in config.py, not in the browser.
"""

import asyncio
import json
import os
import tempfile
from flask import Flask, request, jsonify, Response, send_from_directory

import config
from agents.orchestrator import OrchestratorAgent

app = Flask(__name__, static_folder="static")

# Validate config on startup
if config.API_KEY == "YOUR_API_KEY_HERE" or not config.API_KEY.strip():
    print("\n" + "="*60)
    print("  ⚠️  No API key set!")
    print("  Open config.py and paste your API key.")
    print("="*60 + "\n")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/config-info")
def config_info():
    """Tells the frontend which provider is configured."""
    ready = config.API_KEY not in ("YOUR_API_KEY_HERE", "", None)
    return jsonify({
        "provider": config.LLM_PROVIDER,
        "ready": ready,
    })


@app.route("/review/stream", methods=["POST"])
def review_stream():
    """SSE endpoint — streams progress then final result."""

    if config.API_KEY in ("YOUR_API_KEY_HERE", "", None):
        def err():
            yield f"data: {json.dumps({'stage':'error','error':'API key not set. Open config.py and add your key.'})}\n\n"
        return Response(err(), content_type="text/event-stream")

    file = request.files.get("pdf_file")
    arxiv_url = request.form.get("arxiv_url", "").strip()

    tmp_path = None
    source = arxiv_url

    if file and file.filename:
        tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        file.save(tmp.name)
        tmp_path = tmp.name
        source = tmp_path

    if not source:
        def err():
            yield f"data: {json.dumps({'stage':'error','error':'Upload a PDF or enter an arXiv URL.'})}\n\n"
        return Response(err(), content_type="text/event-stream")

    def generate():
        orchestrator = OrchestratorAgent(config.API_KEY)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        events = []

        async def progress_cb(stage: str, message: str):
            events.append({"stage": stage, "message": message})

        async def run():
            try:
                result = await orchestrator.review(source, progress_cb)
                events.append({"stage": "done", "result": result})
            except Exception as e:
                events.append({"stage": "error", "error": str(e)})

        import threading
        import time

        result_ready = threading.Event()

        def run_in_thread():
            loop.run_until_complete(run())
            result_ready.set()

        thread = threading.Thread(target=run_in_thread, daemon=True)
        thread.start()

        sent_idx = 0
        while not result_ready.is_set() or sent_idx < len(events):
            while sent_idx < len(events):
                evt = events[sent_idx]
                sent_idx += 1
                yield f"data: {json.dumps(evt)}\n\n"
            time.sleep(0.1)

        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)

    return Response(generate(), content_type="text/event-stream")


if __name__ == "__main__":
    app.run(debug=True, port=config.PORT, threaded=True)
