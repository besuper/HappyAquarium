import json
import logging
import mimetypes
import re
from urllib.parse import urlencode

from flask import Flask, Response, abort, render_template, request, send_from_directory

from .config import CONFIG, PROJECT_ROOT
from . import actions
from .storage import PlayerStore, app_user_id, valid_user
from .swf import SILENT_MP3, patched_main_swf

log = logging.getLogger("happyaquarium")

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("application/wasm", ".wasm")

MAIN_SWF = "main_deploy_preloaded.swf"
CROSSDOMAIN = """<?xml version="1.0"?>
<cross-domain-policy><allow-access-from domain="*"/></cross-domain-policy>"""


class CollapseSlashes:
    # The patched SWF requests '/assets////swf/x' (see swf.LOCAL_CDN)

    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        environ["PATH_INFO"] = re.sub(r"/{2,}", "/", environ.get("PATH_INFO", ""))
        return self.app(environ, start_response)


def json_reply(data):
    # No spaces: the client looks for the literal substring "error":0
    return Response(json.dumps(data, separators=(",", ":")), mimetype="application/json")


def create_app(config=CONFIG):
    app = Flask(__name__)
    server = config["server"]
    app.wsgi_app = CollapseSlashes(app.wsgi_app)
    assets_dir = server["assets_dir"]
    players = PlayerStore(server["players_dir"], config)

    def cdn_url():
        return request.host_url + "assets/"

    @app.get("/")
    def play():
        user = request.args.get("user", server["default_user"])
        if not valid_user(user):
            abort(400, "user must be 1-32 characters: letters, digits, _ or -")
        players.load(user)
        flashvars = {
            "swf_to_load": cdn_url() + MAIN_SWF,
            "img_to_load": cdn_url() + "img/loading.png",
            "version": "1",
            "tip_to_display": "",
            "cdn_url": cdn_url(),
            "callback_url": request.host_url.rstrip("/"),
            "app_url": request.host_url,
            "user_id": user,
            "app_user_id": str(app_user_id(user)),
            "app_id": "134920244184",
            "network": "0",
            "language": "en",
            "language_file": "",
            "fb_sig_locale": "en_US",
            "mobile": "0",
            "signed_request": "",
            "user_prefs": "0",
        }
        return render_template("play.html", flashvars=urlencode(flashvars), preloader=cdn_url() + "preloader.swf",
                               ruffle_url=server["ruffle_url"], flash_log=server["flash_log"], user=user)

    @app.get("/assets/<path:path>")
    @app.get("/swf/<path:path>", defaults={"prefix": "swf/"})
    def assets(path, prefix=""):
        path = prefix + path
        if path == MAIN_SWF:
            swf_path = assets_dir / MAIN_SWF
            return Response(patched_main_swf(swf_path, swf_path.stat().st_mtime),
                            mimetype="application/x-shockwave-flash")
        if (assets_dir / path).is_file():
            return send_from_directory(assets_dir, path)
        if path.startswith("swf/sound/") and path.endswith(".mp3"):
            return Response(SILENT_MP3, mimetype="audio/mpeg")
        log.info("missing asset: %s", path)
        abort(404)

    @app.get("/ruffle/<path:path>")
    def ruffle(path):
        return send_from_directory(PROJECT_ROOT / "ruffle", path)

    @app.get("/crossdomain.xml")
    def crossdomain():
        return Response(CROSSDOMAIN, mimetype="text/xml")

    @app.route("/comm/<action>.php", methods=["GET", "POST"])
    def comm(action):
        params = request.values.to_dict()
        user = params.get("user_id", "")
        if not valid_user(user):
            return json_reply({"error": 403})
        entry = actions.get(action)
        if entry is None:
            log.warning("unhandled comm call %s %s", action, {k: v[:80] for k, v in params.items()})
            return json_reply({"error": 0})

        handler, saves = entry
        player = players.load(user)
        reply = handler(actions.Context(player, params, cdn_url(), config))
        if saves:
            players.save(player)
            log.info("comm %s -> error=%s", action, reply.get("error"))
        return json_reply(reply)

    @app.post("/debug/flash-log")
    def flash_log():
        if server["flash_log"]:
            log.info("[flash] %s", request.get_data(as_text=True).strip())
        return "", 204

    return app
