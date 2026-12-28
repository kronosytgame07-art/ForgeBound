"""Process Hatchery Chamber, Guild Hall backdrop, and 4 Draconic Egg sprites into crisp game-ready PNGs."""
import glob
import os
from PIL import Image
from process_backdrops import pixel_snap
from process_master_sprites import chroma_key_magenta, extract_connected_sprites, pixel_fit

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a26590b3-20a8-48be-8976-304f09f4d288"
ENV_DIR = "/home/antigravity/forgebound/godot_project/assets/sprites/environments"
FAM_DIR = "/home/antigravity/forgebound/godot_project/assets/sprites/familiars"


def find_latest(prefix):
    matches = sorted(
        glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.jpg"))
        + glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.png"))
    )
    if not matches:
        raise FileNotFoundError(f"Missing generated asset: {prefix}")
    return matches[-1]


def main():
    # 1. Hatchery Chamber & Guild Hall crisp pixel-snapped backdrops
    hatch = pixel_snap(Image.open(find_latest("hatchery_room_bg")).convert("RGB"), 360, 202, colors=56)
    hatch.save(os.path.join(ENV_DIR, "hatchery_room_bg.png"))

    guild = pixel_snap(Image.open(find_latest("guild_hall_bg")).convert("RGB"), 360, 175, colors=56)
    guild.save(os.path.join(ENV_DIR, "guild_hall_bg.png"))

    # 2. Extract 4 Draconic Eggs cleanly
    eggs_raw = chroma_key_magenta(Image.open(find_latest("sheet_dragon_eggs")))
    eggs = extract_connected_sprites(eggs_raw, 4)
    for idx, egg in enumerate(eggs):
        fitted = pixel_fit(egg, 48, 56, margin=2, bottom_align=True)
        fitted.save(os.path.join(FAM_DIR, f"egg_{idx + 1}.png"))

    print("Processed hatchery_room_bg.png, guild_hall_bg.png, and egg_1..4.png cleanly!")


if __name__ == "__main__":
    main()
