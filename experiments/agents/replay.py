"""Loopback chat-completions fixture. Real SDK/tools, deliberately scripted model replies."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading


@contextmanager
def replay(mode="repair", *, expected_key=None):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            assert self.path == "/v1/chat/completions", self.path
            if expected_key and self.headers.get("Authorization") != f"Bearer {expected_key}":
                self.send_error(401)
                return
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append(payload)
            if mode == "director":
                assert payload["stream"] is True
                if len(requests) == 1:
                    args = json.dumps({"task": "Implement and test volume(a, b, c)"})
                    call = dict(index=0, id="delegate", type="function",
                                function=dict(name="openhands", arguments=args))
                    choice = dict(delta=dict(tool_calls=[call]), finish_reason="tool_calls")
                else:
                    choice = dict(delta=dict(content="verified"), finish_reason="stop")
                chunk = json.dumps({"choices": [choice]})
                self.respond(f"data: {chunk}\n\ndata: [DONE]\n\n".encode(), "text/event-stream")
                return
            prompt = next(m["content"] for m in payload["messages"] if m["role"] == "user")
            match = re.search(r"create (/.+?)/solution.py", str(prompt))
            folder = match[1]
            calls = [
                ("file_editor", dict(command="create", path=folder + "/solution.py",
                                     file_text="def volume(a, b, c):\n    return a + b + c\n")),
                ("file_editor", dict(command="create", path=folder + "/test_solution.py",
                                     file_text="import unittest\nfrom solution import volume\n"
                                     "class Test(unittest.TestCase):\n"
                                     "    def test_volume(self):\n        self.assertEqual(volume(2,3,4),24)\n")),
                ("terminal", dict(command="python -B -m unittest -v test_solution")),
                ("file_editor", dict(command="str_replace", path=folder + "/solution.py",
                                     old_str="a + b + c", new_str="a * b * c")),
                ("terminal", dict(command="python -B -m unittest -v test_solution")),
            ]
            if mode == "forbidden":
                calls = [("terminal", dict(command="echo unauthorized"))]
            if mode == "incomplete":
                calls = calls[:3]
            index = len(requests) - 1
            message = {"role": "assistant", "content": "Done"}
            if index < len(calls):
                name, args = calls[index]
                message.update(content=None, tool_calls=[dict(id=f"tool_{index}", type="function",
                              function=dict(name=name, arguments=json.dumps(args)))])
            body = json.dumps(dict(id=f"chatcmpl-{index}", object="chat.completion", created=1,
                              model=payload["model"], choices=[dict(index=0, message=message,
                              finish_reason="tool_calls" if "tool_calls" in message else "stop")],
                              usage=dict(prompt_tokens=1, completion_tokens=1, total_tokens=2))).encode()
            self.respond(body, "application/json")

        def respond(self, body, content_type):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/v1", requests
        finally:
            server.shutdown()
            thread.join()
