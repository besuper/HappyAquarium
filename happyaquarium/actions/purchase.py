import time

from . import action
from ._common import ERR_NOT_ENOUGH_MONEY, ERR_UNKNOWN_ITEM, find_tank, pay
from ..game import catalog, growth, treasure
from ..storage import new_tank_item


def buy_item(ctx, item_id, quantity):
    item = catalog.ITEMS[item_id]
    if not pay(ctx.player, item["coin_cost"] * quantity, item["action_point_cost"] * quantity):
        return {"error": ERR_NOT_ENOUGH_MONEY}

    player = ctx.player
    tank = find_tank(player, int(ctx.params.get("user_tank_id", 1)))
    bought = []
    for _ in range(quantity):
        row = new_tank_item(player["next_tank_item_id"], item_id, ctx.params.get("item_name") or item["title"],
                            ctx.config["fish"]["hunger_when_bought"],
                            user_tank_id=tank["user_tank_id"], sex=int(ctx.params.get("sex", 1)), age=0)
        player["next_tank_item_id"] += 1
        tank["items"].append(row)
        bought.append(row)
    return {"error": 0, "items": bought, "coins": player["coins"], "pearls": player["pearls"]}


def buy_food(ctx, food, quantity):
    player = ctx.player
    if not pay(player, food["coin_cost"] * quantity, food["action_point_cost"] * quantity):
        return {"error": ERR_NOT_ENOUGH_MONEY}
    food_type = str(catalog.FOOD_ITEM_TYPES[food["item_type"]])
    player["foods"][food_type] = player["foods"].get(food_type, 0) + food["food_amount"] * quantity

    return {"error": 0, "foods": [{"food_type_id": int(food_type), "amount": player["foods"][food_type]}],
            "coins": player["coins"], "pearls": player["pearls"]}


def grow_fish(ctx):
    tank_item_id = int(ctx.params.get("tank_item_id", 0))
    row = next((r for tank in ctx.player["tanks"] for r in tank["items"] if r["tankItemId"] == tank_item_id), None)
    now = int(time.time())
    # Eggs, adults and objects cannot grow: refuse before taking the money
    if row is None or not 0 <= growth.level(row, now) < growth.ADULT:
        return {"error": ERR_UNKNOWN_ITEM}
    if not pay(ctx.player, catalog.INSTANT_ADULT["coin_cost"], catalog.INSTANT_ADULT["action_point_cost"]):
        return {"error": ERR_NOT_ENOUGH_MONEY}
    row["age"] = catalog.ITEMS[row["itemId"]]["growth_rate"] * growth.ADULT
    row["last_age_update"] = now
    return {"error": 0, "coins": ctx.player["coins"], "pearls": ctx.player["pearls"]}


def replay_daily_treasure(ctx):
    pearls = ctx.config["daily_treasure"]["replay_pearls"]
    if not pay(ctx.player, 0, pearls):
        return {"error": ERR_NOT_ENOUGH_MONEY}
    coins = treasure.payout(ctx.player["tanks"][0], int(time.time()), ctx.config)
    ctx.player["coins"] += coins
    return {"error": 0, "coin_payout": coins, "coins": ctx.player["coins"], "pearls": ctx.player["pearls"]}


@action("purchase")
def purchase(ctx):
    store_id = int(ctx.params.get("store_item_id", -1))
    quantity = max(1, int(ctx.params.get("quantity", 1)))
    if store_id == catalog.DAILY_TREASURE_STORE_ID:
        reply = replay_daily_treasure(ctx)
    elif store_id == catalog.INSTANT_ADULT_STORE_ID:
        reply = grow_fish(ctx)
    elif store_id in catalog.FOOD_STORE:
        reply = buy_food(ctx, catalog.FOOD_ITEMS[catalog.FOOD_STORE[store_id]], quantity)
    elif store_id in catalog.STORE:
        reply = buy_item(ctx, catalog.STORE[store_id], quantity)
    else:
        reply = {"error": ERR_UNKNOWN_ITEM}
    return {"purchase_id": int(ctx.params.get("purchase_id", 0)), **reply}
