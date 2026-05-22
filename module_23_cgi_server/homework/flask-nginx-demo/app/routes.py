import json
import re
import time


class WSGIApplication:
    def __init__(self):
        self.routes = []

    def route(self, path: str):
        def decorator(func):
            pattern = re.compile("^" + re.sub(r"<([^>]+)>", r"(?P<\1>[^/]+)", path) + "/?$")
            self.routes.append((pattern, func))
            return func
        return decorator

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "/")

        for pattern, handler in self.routes:
            match = pattern.match(path)
            if match:
                result = handler(**match.groupdict())
                body = json.dumps(result, ensure_ascii=False).encode("utf-8")
                start_response(
                    "200 OK",
                    [
                        ("Content-Type", "application/json; charset=utf-8"),
                        ("Content-Length", str(len(body))),
                    ],
                )
                return [body]

        body = json.dumps({"error": "Not Found"}, ensure_ascii=False).encode("utf-8")
        start_response(
            "404 Not Found",
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
            ],
        )
        return [body]


app = WSGIApplication()


@app.route("/hello")
def say_hello():
    return {"response": "Hello, world!"}


@app.route("/hello/<name>")
def say_hello_with_name(name):
    return {"response": f"Hello, {name}!"}


@app.route("/long_task")
def long_task():
    time.sleep(300)
    return {"message": "We did it!"}
