"""
Self-check for Flex Script's update / detection helpers.

Run:  python selfcheck.py

Everything happens in temporary folders. The functions that would look at the real computer
(Steam libraries, the Documents folder, the Steam Web API, the Flex Script folder) are replaced
first, so this never touches your game, your mods or the network.
"""
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flexScript as fs  # noqa: E402  (the module only runs its menus under __main__)


SANDBOX = tempfile.mkdtemp(prefix="flexscript_selfcheck_")
APP_DIR = os.path.join(SANDBOX, "app")
os.makedirs(APP_DIR)

# --- Keep the check away from the real machine --------------------------------------------
fs.application_directory = lambda: APP_DIR
fs.steam_library_folders = lambda: []
fs.stellaris_user_directory = lambda game_dir=None: None
fs.fetch_workshop_details = lambda item_ids, timeout=6: {}
fs.separator_timer = lambda *args, **kwargs: None
fs.separator_btimer = lambda *args, **kwargs: None
fs.custom_sleep = lambda *args, **kwargs: None


def write(path, text, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write((b"\xef\xbb\xbf" if bom else b"") + data)
    return path


def read(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8")


LAUNCHER_SETTINGS = """{
\t"gameId": "stellaris",
\t"version": "Corona Borealis v4.6.0 (3d1a)",
\t"rawVersion": "v4.6.0",
\t"gameDataPath": "%USER_DOCUMENTS%/Paradox Interactive/Stellaris",
\t"exeArgs": [ "-gdpr-compliant" ]
\t\t,"ingameSettingsLayoutPath": "./settings-layout.json"
}
"""

VANILLA_DEFINES = """NGameplay = {
\tSOME_ARRAY = { 1 2 3 }   # an array value
\tETHOS_MAX_POINTS\t\t\t\t\t= 3\t\t# Number of points which you can spend on a country's ethos.
\tGOVERNMENT_CIVIC_POINTS_BASE\t\t= 2\t\t# Base amount of civic points
}
NGraphics = {
\tCOLOR = "#ffffff"
}
"""

MPP_DEFINES = "NGameplay = {\n\tETHOS_MAX_POINTS = 5\n\tGOVERNMENT_CIVIC_POINTS_BASE = 5\n}\n"

VANILLA_SPECIES = """# species_trait_points: base number of species trait points
@robot_trait_points = 0
@robot_max_traits = 4
@machine_trait_points = 1
@machine_max_traits = 5
@species_trait_points = 2
@species_max_traits = 5

BIOLOGICAL = {
\tspecies_trait_points = @species_trait_points
\tspecies_max_traits = @species_max_traits
\tresources = { category = planet_pops }
}
MACHINE = {
\tspecies_trait_points = @machine_trait_points
\trobotic = yes
}
NEW_IN_THIS_PATCH = {
\tuses_modifiers = no
}
"""

MPP_SPECIES_OLD = """@robot_trait_points = 1
@robot_max_traits = 5
@machine_trait_points = 4
@machine_max_traits = 8
@species_trait_points = 5
@species_max_traits = 8
@removed_by_paradox = 3

BIOLOGICAL = {
\tspecies_trait_points = @species_trait_points
}
"""

ACF = """"AppWorkshop"
{
\t"appid"\t\t"281990"
\t"WorkshopItemsInstalled"
\t{
\t\t"3038118849"
\t\t{
\t\t\t"size"\t\t"749395"
\t\t\t"timeupdated"\t\t"1795771157"
\t\t}
\t}
\t"WorkshopItemDetails"
\t{
\t\t"3038118849"
\t\t{
\t\t\t"timeupdated"\t\t"1795771157"
\t\t\t"latest_timeupdated"\t\t"1795999999"
\t\t}
\t}
}
"""


def make_mpp(root, supported="v4.6.*", defines_name="mpp_defines.txt"):
    mpp = os.path.join(root, "steamapps", "workshop", "content", "281990", "3038118849")
    write(os.path.join(mpp, "descriptor.mod"),
          'version="1.0"\r\nname="More Picks and Points: Traits, Civics, Ethics [FLEX EDITION]"\r\n'
          f'supported_version="{supported}"\r\nremote_file_id="3038118849"\r\n', bom=True)
    write(os.path.join(mpp, "common", "defines", defines_name), MPP_DEFINES)
    write(os.path.join(mpp, "common", "species_archetypes", "mpp_species_archetypes.txt"), MPP_SPECIES_OLD)
    write(os.path.join(root, "steamapps", "workshop", "appworkshop_281990.acf"), ACF)
    return mpp


def make_game(root, raw_version="v4.6.0"):
    game = os.path.join(root, "steamapps", "common", "Stellaris")
    write(os.path.join(game, "stellaris.exe"), "")
    write(os.path.join(game, "launcher-settings.json"), LAUNCHER_SETTINGS.replace("v4.6.0", raw_version))
    write(os.path.join(game, "common", "defines", "00_defines.txt"), VANILLA_DEFINES)
    write(os.path.join(game, "common", "defines", "00_defines_additional_content.txt"), "NOther = {\n\tFOO = 1\n}\n")
    write(os.path.join(game, "common", "species_archetypes", "00_species_archetypes.txt"), VANILLA_SPECIES)
    return game


# --- Tests -------------------------------------------------------------------------------------

def test_versions():
    assert fs.parse_version_parts("Corona Borealis v4.6.0 (3d1a)") == ["4", "6", "0"]
    assert fs.version_key("v4.10.2") == (4, 10, 2)
    assert fs.version_key(None) is None
    assert fs.supported_version_for("v4.6.0") == "v4.6.*"
    assert fs.supported_version_for("4.10.1") == "v4.10.*"
    assert fs.supported_version_for("garbage") is None
    cases = [
        ("v4.6.*", "v4.6.0", True), ("v4.4.*", "v4.6.0", False), ("v4.*", "v4.6.0", True),
        ("v*.*.*", "v4.6.0", True), ("3.10.*", "v4.6.0", False), ("v4.6.0", "v4.6.0", True),
        ("v4.6.1", "v4.6.0", False), ("4.10.*", "v4.1.0", False), ("v4.6", "v4.6.3", True),
        (None, "v4.6.0", False),
    ]
    for supported, game, expected in cases:
        assert fs.supported_version_matches(supported, game) is expected, (supported, game)


def test_read_game_version():
    game = make_game(os.path.join(SANDBOX, "version_lib"))
    assert fs.read_game_version(game) == "v4.6.0"
    # Broken JSON still works through the regex fallback
    write(os.path.join(game, "launcher-settings.json"), '{ "rawVersion": "v4.7.1", oops }')
    assert fs.read_game_version(game) == "v4.7.1"
    assert fs.read_game_version(os.path.join(SANDBOX, "missing")) is None
    assert fs.read_game_version(None) is None


def test_descriptor_bump_keeps_everything_else():
    path = write(os.path.join(SANDBOX, "desc", "descriptor.mod"),
                 'name="X"\r\nsupported_version="v4.4.*"\r\nremote_file_id="1"\r\n', bom=True)
    assert fs.read_descriptor(path) == {"name": "X", "supported_version": "v4.4.*", "remote_file_id": "1"}
    assert fs.set_descriptor_supported_version(path, "v4.6.*") is True
    with open(path, "rb") as handle:
        raw = handle.read()
    assert raw.startswith(b"\xef\xbb\xbf"), "BOM must be kept"
    assert raw[3:] == b'name="X"\r\nsupported_version="v4.6.*"\r\nremote_file_id="1"\r\n'
    assert fs.set_descriptor_supported_version(path, "v4.6.*") is False
    # bump_descriptors leaves descriptors that already cover the game alone
    broad = write(os.path.join(SANDBOX, "desc2", "descriptor.mod"), 'name="Y"\nsupported_version="v4.*"\n')
    missing = write(os.path.join(SANDBOX, "desc3", "descriptor.mod"), 'name="Z"')
    changes = fs.bump_descriptors([path, broad, missing, path], "v4.7.0")
    assert [(os.path.basename(os.path.dirname(p)), old, new) for p, old, new in changes] == [
        ("desc", "v4.6.*", "v4.7.*"), ("desc3", None, "v4.7.*")]
    assert 'supported_version="v4.*"' in read(broad)
    assert read(missing) == 'name="Z"\nsupported_version="v4.7.*"\n'


def test_vdf_and_workshop_manifest():
    state = fs.parse_workshop_item_state(ACF, "3038118849")
    assert state == {"timeupdated": 1795771157, "latest_timeupdated": 1795999999, "needs_update": True}
    assert fs.parse_workshop_item_state(ACF, "1") is None
    libraries = fs.parse_library_folders(
        '"libraryfolders"\n{\n\t"0"\n\t{\n\t\t"path"\t\t"C:\\\\Program Files (x86)\\\\Steam"\n\t}\n'
        '\t"1"\n\t{\n\t\t"path"\t\t"E:\\\\SteamLibrary"\n\t}\n}\n')
    assert libraries == ["C:\\Program Files (x86)\\Steam", "E:\\SteamLibrary"]
    old_format = fs.parse_library_folders('"LibraryFolders"\n{\n\t"TimeNextStatsReport"\t"1"\n\t"1"\t"D:\\\\Games"\n}')
    assert old_format == ["D:\\Games"]


def test_resolve_mpp_directory():
    lib = os.path.join(SANDBOX, "resolve_lib")
    mpp = make_mpp(lib)
    content = os.path.dirname(mpp)
    assert fs.resolve_mpp_directory(mpp) == mpp
    assert fs.resolve_mpp_directory(content) == mpp                       # the old saved-path bug
    assert fs.resolve_mpp_directory(os.path.join(lib, "steamapps", "workshop")) == mpp
    assert fs.resolve_mpp_directory(lib) == mpp
    assert fs.resolve_mpp_directory(os.path.join(SANDBOX, "nothing")) is None
    assert fs.is_mpp_directory(content) is False
    assert fs.workshop_manifest_path(mpp) == os.path.join(lib, "steamapps", "workshop", "appworkshop_281990.acf")


def test_sync_defines_text():
    index = fs.index_define_keys([VANILLA_DEFINES])
    assert index["ETHOS_MAX_POINTS"] == "NGameplay" and index["COLOR"] == "NGraphics"
    # Value change only: edited in place
    text, notes = fs.sync_defines_text(index, MPP_DEFINES, {"ETHOS_MAX_POINTS": 6, "GOVERNMENT_CIVIC_POINTS_BASE": 7})
    assert text == "NGameplay = {\n\tETHOS_MAX_POINTS = 6\n\tGOVERNMENT_CIVIC_POINTS_BASE = 7\n}\n" and notes == []
    # No values: nothing changes (old code would have written "None")
    assert fs.sync_defines_text(index, MPP_DEFINES, {"ETHOS_MAX_POINTS": None})[0] == MPP_DEFINES
    # Empty / missing file: a minimal override is created
    text, _ = fs.sync_defines_text(index, "", {"ETHOS_MAX_POINTS": 4, "GOVERNMENT_CIVIC_POINTS_BASE": None})
    assert text == "NGameplay = {\n\tETHOS_MAX_POINTS = 4\n}\n"
    # Paradox moved a key to another block: the override follows it
    moved_index = dict(index, GOVERNMENT_CIVIC_POINTS_BASE="NPolitics")
    text, notes = fs.sync_defines_text(moved_index, MPP_DEFINES, {"ETHOS_MAX_POINTS": 5, "GOVERNMENT_CIVIC_POINTS_BASE": 5})
    assert text == "NGameplay = {\n\tETHOS_MAX_POINTS = 5\n}\nNPolitics = {\n\tGOVERNMENT_CIVIC_POINTS_BASE = 5\n}\n"
    assert any("moved from NGameplay to NPolitics" in note for note in notes)
    # A key Paradox removed is reported
    _, notes = fs.sync_defines_text({"ETHOS_MAX_POINTS": "NGameplay"}, MPP_DEFINES, {})
    assert any("GOVERNMENT_CIVIC_POINTS_BASE was not found" in note for note in notes)
    # In-place edit keeps alignment and comments
    text, found = fs.set_define_value(VANILLA_DEFINES, "ETHOS_MAX_POINTS", 9)
    assert found and "\tETHOS_MAX_POINTS\t\t\t\t\t= 9\t\t# Number of points" in text


def test_sync_species_text():
    values = {"machine_trait_points": 5, "machine_max_traits": 6, "species_trait_points": 9, "species_max_traits": None}
    text, notes = fs.sync_species_text(VANILLA_SPECIES, MPP_SPECIES_OLD, values)
    variables = fs.parse_scripted_variables(text)
    assert variables == {"robot_trait_points": "1", "robot_max_traits": "5", "machine_trait_points": "5",
                         "machine_max_traits": "6", "species_trait_points": "9", "species_max_traits": "8"}
    assert "NEW_IN_THIS_PATCH = {" in text and "resources = { category = planet_pops }" in text
    assert "removed_by_paradox" not in text
    assert any("Kept MPP's @robot_trait_points = 1" in note for note in notes)
    assert any("@removed_by_paradox" in note for note in notes)


def test_sync_mpp_files_end_to_end():
    lib = os.path.join(SANDBOX, "sync_lib")
    game, mpp = make_game(lib), make_mpp(lib)
    paths = (os.path.join(game, "common", "defines", "00_defines.txt"),
             os.path.join(game, "common", "species_archetypes", "00_species_archetypes.txt"),
             os.path.join(mpp, "common", "defines", "mpp_defines.txt"),
             os.path.join(mpp, "common", "species_archetypes", "mpp_species_archetypes.txt"))
    defines_values = {"ETHOS_MAX_POINTS": 5, "GOVERNMENT_CIVIC_POINTS_BASE": 6}
    species_values = {"machine_trait_points": 4, "machine_max_traits": 8, "species_trait_points": 5, "species_max_traits": 8}
    backup_root = os.path.join(APP_DIR, fs.backups_folder_name)
    shutil.rmtree(backup_root, ignore_errors=True)
    changed, notes = fs.sync_mpp_files(*paths, defines_values, species_values)
    assert changed == [paths[2], paths[3]]
    assert read(paths[2]) == "NGameplay = {\n\tETHOS_MAX_POINTS = 5\n\tGOVERNMENT_CIVIC_POINTS_BASE = 6\n}\n"
    assert "NEW_IN_THIS_PATCH" in read(paths[3])
    backups = os.listdir(backup_root)
    assert len(backups) == 1 and not any(name.endswith(".fstmp") for name in os.listdir(os.path.dirname(paths[2])))
    assert sorted(os.listdir(os.path.join(backup_root, backups[0]))) == ["mpp_defines.txt", "mpp_species_archetypes.txt"]
    assert read(os.path.join(backup_root, backups[0], "mpp_defines.txt")) == MPP_DEFINES   # the old content
    # Running again changes nothing
    assert fs.sync_mpp_files(*paths, defines_values, species_values)[0] == []
    # Old MPP layout: a defines file named like vanilla's must stay a full copy
    old_layout = os.path.join(mpp, "common", "defines", "00_defines.txt")
    write(old_layout, VANILLA_DEFINES.replace("= 3", "= 5"))
    fs.sync_mpp_files(paths[0], paths[1], old_layout, paths[3], {"ETHOS_MAX_POINTS": None, "GOVERNMENT_CIVIC_POINTS_BASE": 4}, species_values)
    full = fs.parse_define_entries(read(old_layout))
    assert ("NGraphics", "COLOR", '"#ffffff"') in full
    assert ("NGameplay", "ETHOS_MAX_POINTS", "5") in full and ("NGameplay", "GOVERNMENT_CIVIC_POINTS_BASE", "4") in full
    assert fs.read_mpp_values(paths[2], paths[3])["GOVERNMENT_CIVIC_POINTS_BASE"] == "6"
    # Presets write only MPP's two defines; an old vanilla-named file only gets its values changed
    fs.defines_van_file_path = paths[0]
    fresh = os.path.join(mpp, "common", "defines", "fresh", "mpp_defines.txt")
    fs.write_mpp_defines(fresh, 7, 8)
    assert read(fresh) == "NGameplay = {\n\tETHOS_MAX_POINTS = 7\n\tGOVERNMENT_CIVIC_POINTS_BASE = 8\n}\n"
    fs.write_mpp_defines(old_layout, 9, 9)
    assert ("NGraphics", "COLOR", '"#ffffff"') in fs.parse_define_entries(read(old_layout))
    assert ("NGameplay", "ETHOS_MAX_POINTS", "9") in fs.parse_define_entries(read(old_layout))
    fs.defines_van_file_path = None


def test_discover_symbiosis_and_conflicts():
    user = os.path.join(SANDBOX, "user")
    mod_root = os.path.join(user, "mod")
    symbiosis = os.path.join(mod_root, "stellar_symbiosis_dev", "symbiosis")
    write(os.path.join(symbiosis, "descriptor.mod"),
          'name="Autonomus: Corpora Stellarum"\nversion="0.1.0"\nsupported_version="v4.6.*"\n')
    write(os.path.join(symbiosis, fs.symbiosis_fingerprint), "@sym_x = 1\n")
    # Renamed again some day: still found through its sym_ fingerprint file
    fingerprinted = os.path.join(mod_root, "renamed_again")
    write(os.path.join(fingerprinted, "descriptor.mod"), 'name="Some Future Name"\n')
    write(os.path.join(fingerprinted, fs.symbiosis_fingerprint), "@sym_x = 1\n")
    assert fs.is_symbiosis_folder(symbiosis) and fs.is_symbiosis_folder(fingerprinted)
    assert fs.is_symbiosis_folder(os.path.join(SANDBOX, "x", "stellar_symbiosis_dev", "symbiosis"))   # by folder only
    assert not fs.is_symbiosis_folder(os.path.join(mod_root, "stellar_symbiosis_dev", "phase1"))
    write(os.path.join(symbiosis, "common", "governments", "civics", "sym_civics.txt"),
          "civic_sym_corporate_security_state = {\n}\n# civic_commented_out = {\ncivic_sym_corporate_private = {\n}\n")
    write(os.path.join(mod_root, "stellar_symbiosis_dev", "phase1", "other", "descriptor.mod"), 'name="Other Mod"\n')
    write(os.path.join(mod_root, "_codex_backups", "copy", "descriptor.mod"), 'name="Stellar Symbiosis"\n')
    write(os.path.join(mod_root, "stellar_symbiosis_dev", ".git", "descriptor.mod"), 'name="Stellar Symbiosis"\n')
    write(os.path.join(mod_root, "symbiosis_launcher.mod"),
          'name="Stellar Symbiosis"\npath="mod/stellar_symbiosis_dev/symbiosis"\n')
    workshop = os.path.join(SANDBOX, "ws", "281990")
    write(os.path.join(workshop, "123", "descriptor.mod"), 'name="Some Workshop Mod"\nremote_file_id="123"\n')

    mods = fs.discover_mods(user, [workshop])
    found = fs.find_symbiosis_mods(mods)
    assert [mod["name"] for mod in found] == ["Autonomus: Corpora Stellarum", "Some Future Name"], found
    entry = found[0]
    assert os.path.normcase(entry["path"]) == os.path.normcase(os.path.normpath(symbiosis))
    assert entry["source"] == "local" and entry["version"] == "0.1.0" and len(entry["descriptors"]) == 2
    assert {mod["name"] for mod in mods} == {"Autonomus: Corpora Stellarum", "Some Future Name", "Other Mod", "Some Workshop Mod"}
    assert fs.find_named_mods(mods, "stellar symbiosis") == []          # old name only on the backup / .git copies
    found = found[:1]
    assert fs.count_mod_civics(symbiosis) == ["civic_sym_corporate_security_state", "civic_sym_corporate_private"]

    mpp = make_mpp(os.path.join(SANDBOX, "conflict_lib"))
    assert fs.scan_mod_conflicts(symbiosis, mpp) == []
    write(os.path.join(symbiosis, "common", "defines", "mpp_defines.txt"), "NGameplay = {\n\tGOVERNMENT_CIVIC_POINTS_BASE = 3\n}\n")
    write(os.path.join(symbiosis, "common", "species_archetypes", "sym_arch.txt"),
          "# BIOLOGICAL = { commented }\nMACHINE = {\n}\n@species_trait_points = 3\n")
    conflicts = fs.scan_mod_conflicts(symbiosis, mpp)
    assert len(conflicts) == 4, conflicts
    assert any("same file name as MPP" in c for c in conflicts)
    assert any("GOVERNMENT_CIVIC_POINTS_BASE" in c for c in conflicts)
    assert any("archetype(s) MACHINE" in c for c in conflicts)
    assert any("@species_trait_points" in c for c in conflicts)

    # The customization menu hint only appears when Symbiosis was detected
    fs.symbiosis_mods = []
    assert fs.symbiosis_civic_hint(5) is None
    fs.symbiosis_mods = found
    hint = fs.symbiosis_civic_hint(5)
    assert "Autonomus: Corpora Stellarum is installed" in hint
    assert "2 new civics" in hint and "5 -> 6" in hint
    fs.symbiosis_mods = []


def test_workshop_status():
    payload = {"response": {"result": 1, "resultcount": 2, "publishedfiledetails": [
        {"publishedfileid": "3038118849", "result": 1, "title": "MPP", "time_updated": 1796000000},
        {"publishedfileid": "1", "result": 9}]}}
    assert fs.parse_workshop_details(payload) == {"3038118849": {"title": "MPP", "time_updated": 1796000000}}
    assert fs.parse_workshop_details({}) == {}
    mpp = make_mpp(os.path.join(SANDBOX, "status_lib"))
    newer = fs.workshop_item_status("3038118849", mpp, online=True,
                                    fetch=lambda ids: {"3038118849": {"time_updated": 1796000000}})
    assert newer["newer"] and newer["online_ok"] and newer["remote"] == 1796000000
    write(fs.workshop_manifest_path(mpp), ACF.replace("1795999999", "1795771157"))
    same = fs.workshop_item_status("3038118849", mpp, online=True,
                                   fetch=lambda ids: {"3038118849": {"time_updated": 1795771157}})
    assert not same["newer"]
    offline = fs.workshop_item_status("3038118849", mpp, online=False)
    assert offline["local"] == 1795771157 and not offline["newer"]
    assert "up to date" in fs.describe_workshop_status("MPP", offline, online_requested=False)[0]
    assert "NEWER" in fs.describe_workshop_status("MPP", newer)[0]


def test_settings_round_trip():
    old = {  # a v2.1.0 file, as users have it today
        "stellaris_id": "281990", "mod_id": "3038118849", "flex_v": "2.1.0", "mod_v": "1",
        "fs_designed_to_stellaris_v": "3.10.XX", "defines_name": "00_defines.txt",
        "species_arc_name": "00_species_archetypes.txt", "game_directory": "C:/Game/",
        "steam_mods_directory": "C:/content/281990/", "mod_directory": "C:/content/281990/",
        "fs_mode": "RUSH", "previous_fs_mode": "NORMAL", "auto_update_enabled": False,
        "ethos_max_points": 6, "civic_points_base": "6", "machine_trait_points": 5, "machine_max_traits": 6,
        "species_trait_points": 9, "species_max_traits": 8, "virgin": False,
    }
    with open(os.path.join(APP_DIR, "fs_settings.json"), "w", encoding="utf-8") as handle:
        json.dump(old, handle, indent=4)
    assert fs.load_settings(verbose=False) is True
    assert fs.fs_mode == "RUSH" and fs.civic_points_base == 6 and fs.flex_v == "2.1.0"
    assert fs.last_seen_stellaris_v is None and fs.auto_update_on_game_change is True and fs.check_workshop_updates is True
    fs.last_seen_stellaris_v = "v4.6.0"
    fs.save_settings(verbose=False)
    with open(os.path.join(APP_DIR, "fs_settings.json"), encoding="utf-8") as handle:
        saved = json.load(handle)
    assert set(old) <= set(saved), "every key users already have must still be written"
    assert saved["flex_v"] == fs.flex_ab_v and saved["last_seen_stellaris_v"] == "v4.6.0"
    # A broken file does not crash
    with open(os.path.join(APP_DIR, "fs_settings.json"), "w", encoding="utf-8") as handle:
        handle.write("{ not json")
    assert fs.load_settings(verbose=False) is False
    os.remove(os.path.join(APP_DIR, "fs_settings.json"))
    assert fs.load_settings(verbose=False) is False


def test_headless_auto_after_game_update():
    """flexScript --check changes nothing; --auto re-syncs MPP and bumps supported_version once."""
    lib = os.path.join(SANDBOX, "auto_lib")
    game, mpp = make_game(lib, raw_version="v4.7.0"), make_mpp(lib, supported="v4.6.*")
    user = os.path.join(SANDBOX, "auto_user")
    symbiosis = os.path.join(user, "mod", "symbiosis")
    write(os.path.join(symbiosis, "descriptor.mod"), 'name="Stellar Symbiosis"\nsupported_version="v4.6.*"\n')
    write(os.path.join(user, "mod", "ugc_3038118849.mod"), f'name="MPP"\nsupported_version="v4.4.*"\npath="{mpp}"\n'.replace("\\", "/"))
    fs.stellaris_user_directory = lambda game_dir=None: user
    try:
        settings = {"game_directory": game, "mod_directory": os.path.dirname(mpp), "steam_mods_directory": os.path.dirname(mpp),
                    "flex_v": "2.1.2", "fs_mode": "NORMAL", "last_seen_stellaris_v": "v4.6.0",
                    "ethos_max_points": 6, "civic_points_base": 6, "machine_trait_points": 5,
                    "machine_max_traits": 6, "species_trait_points": 9, "species_max_traits": 8}
        with open(os.path.join(APP_DIR, "fs_settings.json"), "w", encoding="utf-8") as handle:
            json.dump(settings, handle)
        before = read(os.path.join(mpp, "common", "defines", "mpp_defines.txt"))

        assert fs.run_headless(apply_changes=False, online=False) == 0
        assert read(os.path.join(mpp, "common", "defines", "mpp_defines.txt")) == before
        assert 'supported_version="v4.6.*"' in read(os.path.join(mpp, "descriptor.mod"))

        assert fs.run_headless(apply_changes=True, online=False) == 0
        assert read(os.path.join(mpp, "common", "defines", "mpp_defines.txt")) == \
            "NGameplay = {\n\tETHOS_MAX_POINTS = 6\n\tGOVERNMENT_CIVIC_POINTS_BASE = 6\n}\n"
        assert 'supported_version="v4.7.*"' in read(os.path.join(mpp, "descriptor.mod"))
        assert 'supported_version="v4.7.*"' in read(os.path.join(user, "mod", "ugc_3038118849.mod"))
        assert 'supported_version="v4.7.*"' in read(os.path.join(symbiosis, "descriptor.mod"))
        with open(os.path.join(APP_DIR, "fs_settings.json"), encoding="utf-8") as handle:
            saved = json.load(handle)
        assert saved["last_seen_stellaris_v"] == "v4.7.0"
        assert os.path.normcase(saved["mod_directory"]) == os.path.normcase(mpp), "the saved MPP path is repaired"

        # A second run finds nothing to do
        state = fs.game_update_state()
        assert not state["changed"] and not state["outdated"]
    finally:
        fs.stellaris_user_directory = lambda game_dir=None: None
        fs.symbiosis_mods = []


if __name__ == "__main__":
    tests = [(name, func) for name, func in sorted(globals().items()) if name.startswith("test_") and callable(func)]
    failures = 0
    import contextlib
    import io
    try:
        for name, func in tests:
            output = io.StringIO()
            try:
                with contextlib.redirect_stdout(output):
                    func()
                print(f"ok    {name}")
            except Exception:
                failures += 1
                print(f"FAIL  {name}")
                print(output.getvalue())
                import traceback
                traceback.print_exc()
    finally:
        shutil.rmtree(SANDBOX, ignore_errors=True)
    print(f"\n{len(tests) - failures}/{len(tests)} checks passed.")
    sys.exit(1 if failures else 0)
