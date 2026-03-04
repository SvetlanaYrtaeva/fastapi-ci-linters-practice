from flask import Flask, request
import subprocess
import shlex

app = Flask(__name__)


@app.route("/ps", methods=["GET"])
def ps() -> str:
    args: list[str] = request.args.getlist('arg')

    ps_args = [shlex.quote(arg) for arg in args]
    command_str = f"ps {' '.join(ps_args)}"

    try:
        command = shlex.split(command_str)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
        )

        if result.returncode == 0:
            output = result.stdout
        else:
            output = result.stderr

        return f"<pre>{output}</pre>"

    except subprocess.TimeoutExpired:
        return "<pre>Command timed out</pre>", 504
    except Exception as e:
        return f"<pre>Internal error: {type(e).__name__}: {e}</pre>", 500


if __name__ == "__main__":
    app.run(debug=True)
