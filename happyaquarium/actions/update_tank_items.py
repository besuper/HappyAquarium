import json

from . import action
from ._common import OK


@action("update_tank_items")
def update_tank_items(ctx):
    items = {row["tankItemId"]: row for tank in ctx.player["tanks"] for row in tank["items"]}

    for moved in json.loads(ctx.params.get("tank_items") or "[]"):
        row = items.get(moved.get("tankItemId"))

        if row is None:
            continue

        for key in ("xLocation", "yLocation", "zLocation"):
            if key in moved:
                row[key] = moved[key]

        if "flipped" in moved:
            row["flipped"] = 1 if moved["flipped"] else 0

    return OK
