import psutil
import time
import platform
import subprocess
from flask import Flask

app = Flask(__name__)

@app.route("/uptime", methods=['GET'])
def uptime() -> str:
    if platform.system() == "Linux":
        result = subprocess.run(['uptime', '-p'], capture_output=True, text=True)
        UPTIME = result.stdout.strip()
    else:
        boot_time = time.time() - psutil.boot_time()
        days = int(boot_time // 86400)
        hours = int((boot_time % 86400) // 3600)
        UPTIME = f"up {days}d {hours}h"
    return f"Current uptime is {UPTIME}"


if __name__ == '__main__':
    app.run(debug=True)