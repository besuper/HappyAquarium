import zlib
from functools import lru_cache
from pathlib import Path

ORIGINAL_CDN = b"https://happy-aquarium-fb.101xp.com/"
LOCAL_CDN = b"/assets/".ljust(len(ORIGINAL_CDN), b"/")

# Client bug: TileList.selectTile() ends with "mSelectedIndex = tile.index" inside its loop, so it always keeps
# the last tile. The tank menu then looks up a locked tank and crashes instead of sending rename_tank.
# One opcode changed (getlocal2 -> getlocal1): "mSelectedIndex = tileToSelect.index".
SELECT_TILE_BUG = bytes.fromhex("d166dc01ab61db01f0cd01d0d266dc0168fc21")
SELECT_TILE_FIX = bytes.fromhex("d166dc01ab61db01f0cd01d0d166dc0168fc21")

# Client bug: TankItem.applyGrowthVitamins() has an empty "if (nightMode)" before "sprite.nightMode = true", so a
# fish grown by day turns dark. The jump now skips that line when it is day.
GROW_NIGHT_BUG = bytes.fromhex("66ef2012000000f0a20cd12661ef20")
GROW_NIGHT_FIX = bytes.fromhex("66ef2012080000f0a20cd12661ef20")

# MPEG-1 Layer III, 128 kbps, 44.1 kHz, mono frames of digital silence.
_SILENT_FRAME = bytes([0xFF, 0xFB, 0x90, 0xC4]) + bytes(413)
SILENT_MP3 = _SILENT_FRAME * 20


@lru_cache(maxsize=4)
def patched_main_swf(path: Path, mtime: float) -> bytes:
    data = path.read_bytes()
    if data[:3] != b"CWS":
        raise ValueError(f"{path.name}: expected a zlib-compressed (CWS) SWF")
    body = zlib.decompress(data[8:])
    if ORIGINAL_CDN in body:
        body = body.replace(ORIGINAL_CDN, LOCAL_CDN)
    body = body.replace(SELECT_TILE_BUG, SELECT_TILE_FIX)
    body = body.replace(GROW_NIGHT_BUG, GROW_NIGHT_FIX)
    return data[:8] + zlib.compress(body)
