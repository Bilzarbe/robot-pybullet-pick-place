"""Create the requested private repository using existing Git Credential Manager login.

Credentials stay in memory and are sent only to api.github.com over HTTPS.
Never prints or persists a credential. Does not start an interactive login.
"""
import argparse
import json
import os
import subprocess
import urllib.error
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("--create", action="store_true")
args = parser.parse_args()
env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
credential = subprocess.run(
    ["git", "-c", "credential.interactive=false", "credential", "fill"],
    input="protocol=https\nhost=github.com\nusername=Bilzarbe\n\n", text=True,
    capture_output=True, env=env, timeout=30,
)
fields = dict(line.split("=", 1) for line in credential.stdout.splitlines() if "=" in line)
if credential.returncode or not fields.get("password"):
    raise SystemExit("No hay una credencial de GitHub utilizable. Es necesario iniciar sesion.")
token = fields.pop("password")


def api(path, data=None):
    request = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json", "User-Agent": "robot-pybullet-project",
                 "X-GitHub-Api-Version": "2022-11-28"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


account = api("/user")["login"]
print("Cuenta de GitHub: " + account)
name = "robot-pybullet-pick-place"
try:
    repo = api("/repos/" + account + "/" + name)
    if not repo["private"]:
        raise SystemExit("Ya existe un repositorio publico con ese nombre. No se ha modificado.")
    print("Repositorio privado existente: " + repo["html_url"])
except urllib.error.HTTPError as error:
    if error.code != 404:
        raise
    if args.create:
        repo = api("/user/repos", {"name": name, "private": True, "auto_init": False,
                   "description": "Prototipo educativo de pinza virtual con PyBullet, pruebas y seguimiento del proyecto."})
        print("Repositorio privado creado: " + repo["html_url"])
    else:
        print("Nombre disponible: " + name)
