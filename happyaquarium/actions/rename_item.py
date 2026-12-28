from . import action
from ._common import ERR_UNKNOWN_ITEM, OK

# Same limit as the client's rename popup
MAX_ITEM_NAME = 26


@action("rename_item")
def rename_item(ctx):
    tank_item_id = int(ctx.params.get("tank_item_id", 0))
    name = ctx.params.get("item_name", "").strip()[:MAX_ITEM_NAME]
    for tank in ctx.player["tanks"]:
        for row in tank["items"]:
            if row["tankItemId"] == tank_item_id:
                row["name"] = name or row["name"]
                return OK
    return {"error": ERR_UNKNOWN_ITEM}
