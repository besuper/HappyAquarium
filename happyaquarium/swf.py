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

# Full screen: the area around the 760x660 stage becomes visible, and fish swim out of the tank into it (Flash Player
# draws it, Ruffle hides it behind black bars). The client only covers the header and footer, with a white "bleed
# guard" that it hides in full screen. The guard becomes a mask of the tank view, attached to the tank container.
# Every patch keeps the length of the original bytecode.
TANK_MASK_PATCHES = (
    # UI_Main.initBleedGuard: header rectangle -> empty, footer rectangle -> drawRect(0, 64, 760, 520)
    ("24002a60af0166bf56603d66d2584fb56a04", "24002a60af0166bf5624000202024fb56a04"),
    ("2400d160af0166bf5660af0166c056d1a14fb56a04", "2400244060af0166bf56605d66945602024fb56a04"),
    # UI_Main.initBleedGuard: cacheAsBitmap = true -> mouseEnabled = false, so that clicks still reach the tank
    ("668c362661c16e", "668c362761fe5c"),
    # UI_Main.screenChange: no longer hidden in full screen
    ("668c362761dd07", "668c362661dd07"),
    # Main.addedToStageHandler: the "openPremiumStore" callback of the old Facebook page is replaced with
    # "mTankBuffer.mask = ui_mc.mBleedGuard"
    ("60f5042c8db501d066c9274fca1802", "d0669426d0668f26668c3661e82302"),
)

# Typing in full screen: Flash Player blocks the keyboard in the normal full screen mode, so the client leaves it as soon
# as a name is edited. It now uses the "interactive" mode (Flash Player 11.3+, see allowFullScreenInteractive in
# play.html) and no longer leaves it. Every patch keeps the length of the original bytecode.
KEYBOARD_FULLSCREEN_PATCHES = (
    # The name of a dead ad call (same length) becomes the name of the mode
    (b"\x15showBrandboostOverlay".hex(), b"\x15fullScreenInteractive".hex()),
    # StageDisplayState.FULL_SCREEN -> that string (setFullScreen, screenChange, canHideUI)
    ("60df6e66e06e", "2cf09d010202"),
    # RenameFishPopup.textFocusInHandler and TankDisplay.onFocusIn: no more Main.Get().getOutOfFullscreen()
    ("2c0161c402f03960af0146864a004fc82700", "2c0161c402f039" + "02" * 11),
    ("4fe56f02f09c0360af0146864a004fc82700", "4fe56f02f09c03" + "02" * 11),
)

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
    for old, new in TANK_MASK_PATCHES + KEYBOARD_FULLSCREEN_PATCHES:
        body = body.replace(bytes.fromhex(old), bytes.fromhex(new))
    return data[:8] + zlib.compress(body)
