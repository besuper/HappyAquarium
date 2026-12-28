import json

from . import action
from ._common import ERR_UNKNOWN_ITEM, OK

# Same limit as the client's tank name field
MAX_TANK_TITLE = 15


@action("rename_tank")
def rename_tank(ctx):
    data = json.loads(ctx.params["data"])
    title = str(data["title"]).strip()[:MAX_TANK_TITLE]
    # No find_tank here: it falls back to the first tank when the id is unknown
    for tank in ctx.player["tanks"]:
        if tank["user_tank_id"] == int(data["user_tank_id"]):
            tank["title"] = title or tank["title"]
            return OK
    return {"error": ERR_UNKNOWN_ITEM}
