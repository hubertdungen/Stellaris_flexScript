import sys
import os
import re
import time
import string
import json
import shutil
import codecs
import argparse
import subprocess
import urllib.parse
import urllib.request
# import pygame



# Declare IDs, Versions and Mode Variables
stellaris_id = "281990"          # This might need updating if Stellaris' game id changes
mod_id = "3038118849"            # This is the mod id that might need updating if the Mod id changes
flex_v = "2.2.0"                 # Flex Script version (overwritten by the version stored in fs_settings.json when it is loaded)
flex_ab_v = "2.2.0"              # The real constant version of this FS Script
mod_v = "1"                      # Mod version
stellaris_v = "4.6.0"            # Designed for Stellaris Version...
fs_set_st_v = None               # The version of "Designed for Stellaris Version" that was stored last time on the settings file  // This is intended for troubleshooting
virgin = True                    # Is it the first time FS is being run?
fs_mode = "NORMAL"                # NORMAL - Normal mode as it was intended to work /// RUSH - Fast mode, tries to run in the most autonomous & quick way /// DEBUG - Software Dev Mode  // SERVER - Server client ready
previous_fs_mode = "NORMAL"          # The mode that was previously of selecting the SERVER mode...


# Declare Folder Path Variables
game_directory = None         # Stellaris Game folder path
steam_mods_directory = None   # Steam Mods folder path
mod_directory = None          # Mod folder path

# Declare Mod Folderpath Variables
defines_van_folder_path = None  # Vanilla folder paths // paths that go into the folder where defines are at
species_van_folder_path = None
defines_mod_folder_path = None  # Mod folder paths
species_mod_folder_path = None 

# Declare Filepath Variables
defines_van_file_path = None  # Vanilla file paths // paths that go into the file path with the .txt
species_van_file_path = None
defines_mod_file_path = None  # Mod file paths 
species_mod_file_path = None 
fs_settings_present = False   # If fs_settings.js is on the same path of flexScript.exe

# Declare Booleans
optional_semi_search = False
tutorial_active = True
is_any_custom_none = True     # Check if any MPP customization variable is Null / None 
auto_update_enabled = False   # Turns auto-update on or off
mod_update_ready = False      # Becomes True after mod files are updated

# Declare update-awareness variables (stored in fs_settings.json since v2.2.0)
last_seen_stellaris_v = None       # Stellaris "rawVersion" seen on the last run (e.g. "v4.6.0")
auto_update_on_game_change = True  # Re-sync MPP automatically when the Stellaris version changes
check_workshop_updates = True      # Ask Steam's public Web API whether MPP has a newer Workshop version
mpp_local_timeupdated = None       # MPP "timeupdated" from Steam's workshop manifest on the last run
symbiosis_directory = None         # Optional manual path to the Stellar Symbiosis mod folder
symbiosis_mods = []                # Stellar Symbiosis copies detected on this run (not saved)

# Companion mod Flex Script keeps an eye on. Working title "Stellar Symbiosis", renamed by its author on
# 2026-11-29; it keeps its internal "sym_" script prefix, so a file name is used as a fingerprint too.
symbiosis_name = "Autonomus: Corpora Stellarum"
symbiosis_known_names = ("Autonomus: Corpora Stellarum", "Stellar Symbiosis", "Corporate Cosmos")
symbiosis_fingerprint = os.path.join("common", "scripted_variables", "sym_00_config.txt")
symbiosis_folder = os.path.join("stellar_symbiosis_dev", "symbiosis")   # Its development folder (name unchanged)
workshop_api_url = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"
mpp_define_keys = ("ETHOS_MAX_POINTS", "GOVERNMENT_CIVIC_POINTS_BASE")
mpp_species_vars = ("machine_trait_points", "machine_max_traits", "species_trait_points", "species_max_traits")
mpp_archetypes = ("BIOLOGICAL", "ROBOT", "MACHINE", "PRESAPIENT", "LITHOID", "OTHER")
valid_fs_modes = ("NORMAL", "FAST", "RUSH", "DEBUG", "SERVER")
backups_folder_name = "fs_backups"
backups_to_keep = 10

## Declare General Variables
prompt = None
answer = None

## Declare Folder/File Path Keys
workshop_mod_key = "steamapps/workshop"
st_confirmation_key = "stellaris.exe"
descriptor_check = True
defines_name = "00_defines.txt"                     # The name of the file "00_define.txt"               // in case paradox changes it's name
species_arc_name = "00_species_archetypes.txt"      # The name of the file "00_species_archetypes..txt"  // in case paradox changes it's name
defines_mod_name = None
species_mod_arc_name = None
workshop_title = "More Picks and Points: Traits, Civics, Ethics [FLEX EDITION]"
workshop_description_name = "workshop_description.txt"
workshop_changenote_name = "workshop_changenote.txt"


## Declare picks & points
ethos_max_points = None
civic_points_base = None
machine_trait_points = None
machine_max_traits = None
species_trait_points = None
species_max_traits = None

## Declare command dictionaries
p_yes = ["yes", "y", "p_yes"]
p_no = ["no", "n", "p_no"]
p_semi = ["semi", "semi-autonomous", "semiauto", "semiautonomous", "s", "p_semi"]
p_manual = ["manually", "manual", "alternative", "m", "p_manual"]
p_continue = ["", 'y', "yes", "continue", "next", "advance", "proceed", "agreed", "please", "yes, please", "ok", "okey", "avança", "execute", "run", "enter", "confirm", "a", "p_continue"]
p_cancel = ["cancel", "delete", "back", "return", "del", "none", "rewind", "stop", "undo", "go back", "c", "p_cancel"]
p_reset = ["reset", "retry", "replay", "reiniciar", "retentar", "r", "p_reset"]
p_help = ["help", "?", "I need help", "help me", "ajuda", "h", "p_help"]
p_tutorial = ["tutorial", "how to", "how to do this", "explanation", "t", "p_tutorial"]
p_quit = ["q", "quit", "exit", "shut", "shutdown", "turn off", "bye", "bye bye", "see ya", "p_quit"]
p_settings = ["settings", "config", "configuration file", "fs_settings"]
print_tut = ["print_tutorial", "print tutorial", "p_tutorial", "p tutorial"]


## Declare headers
header = f"""
##################################################
#                                                #
#  Welcome to FLEX SCRIPT (FS):                  #
#  Enhancing your Stellaris MPP experience       #
#  "More Picks & Points: Traits|Civics|Ethics"   #
#  [FLEX EDITION]                                #
#                                                #
##################################################

## MPP v{mod_v} - FS v{flex_ab_v}
## Designed for Stellaris {stellaris_v}+
## Stellaris id: {stellaris_id} // MPP Mod id: {mod_id}

Flex Script, empowered by the community and crafted with care by Hubert Dungen,
and with the help of GPT 4, is your gateway to a tailored Stellaris adventure. 
Our script automates the customization of MPP, ensuring your galactic empire 
is uniquely yours.

Attention: MPP impacts both player and NPC Empires, enhancing genetic diversity and realism. 
It is designed for a richer gameplay experience, not as a cheat tool.

Discover my journey and other projects at: https://hubertdungen.com
To know more about this script visit: https://github.com/hubertdungen/Stellaris_flexScript
You can find MPP [FLEX EDITION] at: https://steamcommunity.com/workshop/filedetails/?id=3038118849
Support ongoing development and maintenance at: https://ko-fi.com/hubertkenobi


"MPP" stands for "More Picks & Points"
"FS" stands for "Flex Script"


Launching Flex Script... Please stand by.

--------------------------------------------------
"""


tutorial = """
##############################################
#                                            #
#          Flex Script Tutorial              #
#                                            #
##############################################

Welcome to Flex Script, your Stellaris MPP customization assistant. 
Here are some tips to ensure a smooth experience:

- User-Friendly Questions: The script asks clear, straightforward questions. 
  It intelligently interprets your responses, normalizing text and removing extra spaces.
  Responses have multiple valid forms for your convenience, some doesn't even appear on 
  the description suggestions but are intuitive.

- Sequential Approach: Simply follow the script's prompts one by one. 
  There's no need to rush; each step guides you through the customization process.
  
- You can cancel, reset, quit, tutorial or ask for help at any time just by writing that or similar.

- Autonomy in Detection: Flex Script autonomously detects paths for Stellaris installations and MPP mod folders.
  And its main task is to assist you in MPP mod customization, but will prompt for semi-autonomous or manual input when needed.

- Server Hosting Assistance: This script is tailored for server hosting, facilitating the sharing of mod customizations.
  Just ensure the executable and settings files are in the same folder. If possible, the script will handle the rest, 
  making multiplayer setup with friends a breeze.

- Semi-Automatic Mod Updates: Activate this feature in the settings to keep your mod updated accordingly to Stellaris updates.
  With this, the script will automatically adapt to game updates, reducing your waiting time for manual mod maintenance.

- Game Update Awareness: on every start FS compares the installed Stellaris version with the last run.
  When the game changed, it re-syncs MPP with the new vanilla files and updates the mod's supported_version.
  It also tells you when a newer MPP is on the Steam Workshop. Run "flexScript --auto" to do this without questions.

For additional support or inquiries, consult the README on GitHub or ask on the Steam community page.

Here's to an enhanced and personalized Stellaris MPP experience!

##############################################
"""


## Declare Help texts 
help_parent = None
help_header = """
##############################################
#                                            #
#          Flex Script Help                  #
#                                            #
##############################################

Here are some tips of the {help_parent} menu:
    
"""

## Declare help texts
help_texts = {
    "find_game_folder": (
        "### Help: Find Game Files ###\n"
        "This function searches for the Stellaris game installation directory. "
        "\nIt checks common installation paths and tries to automatically locate the game."
    ),
    "find_mod_folder": (
        "### Help: Find Mod Files ###\n"
        "This function looks for the location of Stellaris mods within the Steam directory. "
        "\nIt aims to find where your Stellaris mods are stored for further customization."
    ),
    "semiautonomous_search_ui": (
        "### Help: Semi-Autonomous Search ###\n"
        "In this semi-autonomous mode, the software asks for a drive letter, then searches "
        "for a possible path for Stellaris or mods." 
        "\nYou should know in what driver your files are placed and then provide the driver letter."
        "\nThe search duration depends on drive size and contents."
    ),
    "insert_path_manually": (
        "### Help: Insert Path Manually ###\n"
        "This option allows you to manually input the full path of a file or directory. "
        "\n\n> Ensure the path is correctly typed and complete."
        "\n> Use this option if automatic or semi-automatic search methods fail to locate the desired path."
        "\n> Don't worry about the direction of slashes ('/') in the path;"
        "\n  the software automatically corrects them if they are inverted."
        "\n> It's not necessary to add or remove the trailing slash ('/');"
        "\n  the software automatically adjusts it for you."
    ),
    "help_prompt": (
        "### Help: Help Menu ###\n"
        "You already are at the \"Tutorial Menu\"... "
        "\nThere is no rush for this process, so you can just enter \"yes\" and go step by step."
        "\nYou can find detailed explanations at the following links:"
        "\n\nFLEX SCRIPT Github page: https://github.com/hubertdungen/Stellaris_flexScript"
        "\nMPP [FLEX EDITION] mod link at: https://steamcommunity.com/workshop/filedetails/?id=3038118849"
    ),
    "main_menu":(
        "### Help: Main Menu ###\n"
        "The main menu provides a central hub for navigating Flex Script's features. "
        "Here's a breakdown of the options available:\n"
        "1. Restart: Resets the entire path finding and customization process.\n"
        "2. Customization Menu: Access the customization interface for Stellaris MPP mod.\n"
        "3. Initial Header: Displays the initial header and information about Flex Script.\n"
        "4. Tutorial: Shows a detailed tutorial to guide new users through Flex Script.\n"
        "5. Settings: Modify script settings like mode (NORMAL, FAST, etc.) and update game/mod IDs.\n"
        "6. Update: Update mod files based on the latest game updates or customization changes.\n"
        "7. Prepare for Server Clients: Setup the script for server client use, optimizing for multiplayer game hosting.\n"
        "8. Quit: Exit Flex Script.\n"
        "9/10. Save / Load the fs_settings.json file.\n"
        "11. Publish: Upload MPP to the Steam Workshop with SteamCMD (shown after an update).\n"
        "12. Check: Stellaris version vs. MPP, newer MPP on the Workshop, and the companion mod\n"
        "    Autonomus: Corpora Stellarum (ex Stellar Symbiosis).\n\n"
        "Each option is designed to provide a specific functionality, from basic setup to advanced customization and preparation for server hosting."   
    ),
    "other": (
        "### Help: General ###\n"
        "This menu has no specific help function. Please navigate back to the previous menus "
        "\nand prompt 'help' for more info, or request a 'tutorial' for general guidance."
    )   
}

def display_main_menu_header():
    global fs_mode, mod_update_ready
    print("\n##############################################")
    print("#               Flex Script Menu             #")
    print("##############################################\n")
    print(f"# Mode: {fs_mode}\n")
    print("\nWelcome to the Flex Script main menu. Here you can:")
    print("1. RESTART:       Restart the path finding and customization process")
    print("                   -> This will delete every value in settings!")
    print("2. CUSTOMIZE:     Go to the customization menu")
    print("3. CREDITS:       Show the initial FS header")
    print("4. TUTORIAL:      View the tutorial")
    print("5. SETTINGS:      Access settings")
    print("6. UPDATE:        Update mod files")
    print("7. SERVER MODE:   Prepare settings for server clients")
    print("8. QUIT:          Quit Flex Script\n")
    print("\n-- SAVE & LOAD --")
    print("9. Save Settings")
    print("10. Load Settings")
    if mod_update_ready:
        print("11. PUBLISH:      Upload mod to Steam")
    print("\n-- UPDATES --")
    print(f"12. CHECK:       Stellaris version, MPP on the Workshop and {symbiosis_name}")
    print("\n\n")


def display_server_mode_header():
    print("\n##############################################")
    print("#         Flex Script Server Mode Menu        #")
    print("##############################################\n")
    print("                                            ")
    print(" # All files are ready.                     ")
    print(" > You can quit and play Stellaris!         ")
    print("\n                                          ")
    print("\nServer Mode Active. Limited menu options:\n")
    print("1. Deactivate SERVER Mode                   ")
    print("2. Restart path and variable finding process")
    print("3. Quit Flex Script\n                       ")



 ### STRING OPERATORS ######################################################################


## String engineering    
def replace_slashes(input_string):
    return input_string.replace("\\", "/")


def separator_timer(timer):
    print("\n\n...\n\n")
    if timer != 0:
        custom_sleep(timer)
        

def separator_btimer(btimer, atimer):
    custom_sleep(btimer)
    print("\n\n...\n\n")
    custom_sleep(atimer)


def custom_sleep(duration):
    global fs_mode
    if fs_mode == "NORMAL":
        time.sleep(duration)
    elif fs_mode == "FAST":
        if duration <= 1:
            time.sleep(0.5)
        else:
            time.sleep(1)
    elif fs_mode == "SERVER":
        if duration <= 1:
            time.sleep(0.05)
        else:
            time.sleep(0.4)
    elif fs_mode in ["RUSH", "DEBUG"]:
        # time.sleep(0)  # No delay for RUSH, DEBUG, and SERVER modes
        if duration <= 1:
            time.sleep(0)
        else:
            time.sleep(0.2)


def print_sep(print_p, sep_timer):
    print(print_p)
    separator_timer(sep_timer)


def misspell_exception():
    separator_timer(1)
    print("You have entered characters, words or phrases other than those that this software is programmed to respond to.")
    separator_timer(1)
    print("Going back a few steps.")
    separator_timer(1)
    custom_sleep(2)
    return


## This is a function to detect the function name and turn it into a "history" string variable
def with_history(func):
    def wrapper(*args, **kwargs):
        # If 'history' is not already in kwargs, set it to the function's name
        if 'history' not in kwargs:
            kwargs['history'] = func.__name__
        return func(*args, **kwargs)
    return wrapper


###########################################################################################






 ### FILE, VERSION, STEAM & MOD HELPERS ###################################################
 #
 # Small, prompt-free helpers. They never call input() or sleep, so they are shared by the
 # interactive menus, the headless --auto/--check modes and selfcheck.py.


## Text files (Paradox script files are UTF-8, sometimes with a BOM)
def read_text_file(file_path):
    """
    Read a text/script file without mangling its bytes.
    Returns (text, has_bom). Bytes that are not valid UTF-8 are kept through 'surrogateescape',
    so write_text_file() writes them back exactly as they were.
    """
    with open(file_path, "rb") as text_file:
        raw = text_file.read()
    has_bom = raw.startswith(codecs.BOM_UTF8)
    if has_bom:
        raw = raw[len(codecs.BOM_UTF8):]
    return raw.decode("utf-8", errors="surrogateescape"), has_bom


def write_text_file(file_path, text, has_bom=False):
    """Write text atomically (temporary file + replace), optionally with a UTF-8 BOM."""
    data = text.encode("utf-8", errors="surrogateescape")
    if has_bom:
        data = codecs.BOM_UTF8 + data
    tmp_path = file_path + ".fstmp"
    with open(tmp_path, "wb") as text_file:
        text_file.write(data)
    os.replace(tmp_path, file_path)


def strip_script_comments(text):
    return re.sub(r"#[^\n]*", "", text or "")


def same_path(path_a, path_b):
    if not path_a or not path_b:
        return False
    return os.path.normcase(os.path.normpath(path_a)) == os.path.normcase(os.path.normpath(path_b))


def unique_paths(paths):
    result, seen = [], set()
    for path in paths:
        if not path:
            continue
        key = os.path.normcase(os.path.normpath(path))
        if key not in seen:
            seen.add(key)
            result.append(path)
    return result


def format_timestamp(timestamp):
    if not timestamp:
        return "unknown"
    try:
        return time.strftime("%Y-%m-%d %H:%M", time.localtime(int(timestamp)))
    except (ValueError, OverflowError, OSError):
        return str(timestamp)


## Versions ("v4.6.0", "Corona Borealis v4.6.0 (3d1a)", "v4.6.*", "3.10.*", "v*.*.*")
def parse_version_parts(version):
    """Return the version components as strings (digits or '*'), or None if there is no version."""
    if not version:
        return None
    match = re.search(r"[\d*]+(?:\.[\d*]+)*", str(version))
    if not match:
        return None
    return [part if part.isdigit() else "*" for part in match.group(0).split(".")]


def version_key(version):
    """Comparable tuple of the numeric components ('*' counts as 0)."""
    parts = parse_version_parts(version)
    if not parts:
        return None
    return tuple(int(part) if part.isdigit() else 0 for part in parts)


def supported_version_for(game_version):
    """'v4.6.0' -> 'v4.6.*' (the supported_version style MPP uses)."""
    parts = parse_version_parts(game_version)
    if not parts or len(parts) < 2 or not parts[0].isdigit() or not parts[1].isdigit():
        return None
    return f"v{int(parts[0])}.{int(parts[1])}.*"


def supported_version_matches(supported_version, game_version):
    """Does a descriptor's supported_version cover this game version? '*' matches anything after it."""
    supported = parse_version_parts(supported_version)
    game = parse_version_parts(game_version)
    if not supported or not game:
        return False
    for index, part in enumerate(supported):
        if part == "*" or index >= len(game):
            return True
        if game[index] == "*" or int(part) != int(game[index]):
            return False
    return True


## Stellaris launcher-settings.json
def read_launcher_settings(game_dir):
    """Parse <game>/launcher-settings.json. Falls back to a regex read if the JSON is malformed."""
    if not game_dir:
        return {}
    settings_path = os.path.join(game_dir, "launcher-settings.json")
    if not os.path.isfile(settings_path):
        return {}
    try:
        text, _ = read_text_file(settings_path)
    except OSError:
        return {}
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except ValueError:
        pass
    data = {}
    for key in ("rawVersion", "version", "gameDataPath"):
        match = re.search(r'"%s"\s*:\s*"([^"]*)"' % key, text)
        if match:
            data[key] = match.group(1)
    return data


def read_game_version(game_dir):
    """Return Stellaris' version as 'vX.Y.Z' (from rawVersion, or version), or None."""
    settings = read_launcher_settings(game_dir)
    parts = parse_version_parts(settings.get("rawVersion") or settings.get("version"))
    if not parts:
        return None
    return "v" + ".".join(parts)


## Mod descriptors (descriptor.mod / ugc_<id>.mod)
def parse_descriptor_text(text):
    info = {}
    for key in ("name", "version", "supported_version", "remote_file_id", "path", "archive"):
        match = re.search(r'^[ \t]*%s[ \t]*=[ \t]*"([^"]*)"' % key, text or "", re.MULTILINE)
        if match:
            info[key] = match.group(1)
    return info


def read_descriptor(descriptor_path):
    try:
        text, _ = read_text_file(descriptor_path)
    except OSError:
        return {}
    return parse_descriptor_text(text)


def set_descriptor_supported_version(descriptor_path, new_version):
    """Set supported_version="..." in a descriptor (only that line changes). Returns True if the file changed."""
    text, has_bom = read_text_file(descriptor_path)
    pattern = re.compile(r'^([ \t]*supported_version[ \t]*=[ \t]*)"([^"]*)"', re.MULTILINE)
    match = pattern.search(text)
    if match:
        if match.group(2) == new_version:
            return False
        text = text[:match.start()] + f'{match.group(1)}"{new_version}"' + text[match.end():]
    else:
        newline = "\r\n" if "\r\n" in text else "\n"
        if text and not text.endswith("\n"):
            text += newline
        text += f'supported_version="{new_version}"{newline}'
    write_text_file(descriptor_path, text, has_bom)
    return True


def bump_descriptors(descriptor_paths, game_version):
    """
    Point supported_version at the current game version ('v4.6.*') in every descriptor that does
    not already cover it. Returns [(path, old_value, new_value)] for the files that changed.
    """
    target = supported_version_for(game_version)
    changes = []
    if not target:
        return changes
    for descriptor_path in unique_paths(descriptor_paths):
        if not os.path.isfile(descriptor_path):
            continue
        old_value = read_descriptor(descriptor_path).get("supported_version")
        if old_value and supported_version_matches(old_value, game_version):
            continue
        if set_descriptor_supported_version(descriptor_path, target):
            changes.append((descriptor_path, old_value, target))
    return changes


## Valve KeyValues files (libraryfolders.vdf, appworkshop_<app>.acf)
def parse_vdf(text):
    """Minimal Valve KeyValues parser -> nested dicts of strings."""
    root = {}
    stack = [root]
    key = None
    token_re = re.compile(r'"((?:\\.|[^"\\])*)"|(\{)|(\})|(//[^\n]*)|([^\s{}"]+)')
    for match in token_re.finditer(text or ""):
        quoted, open_brace, close_brace, comment, bare = match.groups()
        if comment is not None:
            continue
        if open_brace:
            child = {}
            if key is not None:
                stack[-1][key] = child
            stack.append(child)
            key = None
        elif close_brace:
            if len(stack) > 1:
                stack.pop()
            key = None
        else:
            token = re.sub(r"\\(.)", r"\1", quoted) if quoted is not None else bare
            if key is None:
                key = token
            else:
                stack[-1][key] = token
                key = None
    return root


def vdf_get(node, *keys):
    """Case-insensitive nested lookup in a parse_vdf() result."""
    for key in keys:
        if not isinstance(node, dict):
            return None
        wanted = str(key).lower()
        node = next((value for name, value in node.items() if name.lower() == wanted), None)
    return node


## Steam installation and libraries
def steam_root_candidates():
    roots = []
    if os.name == "nt":
        try:
            import winreg
            registry_keys = (
                (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam", "InstallPath"),
            )
            for hive, sub_key, value_name in registry_keys:
                try:
                    with winreg.OpenKey(hive, sub_key) as reg_key:
                        value, _ = winreg.QueryValueEx(reg_key, value_name)
                        if value:
                            roots.append(os.path.normpath(value))
                except OSError:
                    pass
        except ImportError:
            pass
        roots += [r"C:\Program Files (x86)\Steam", r"C:\Program Files\Steam"]
    else:
        home = os.path.expanduser("~")
        roots += [
            os.path.join(home, ".steam", "steam"),
            os.path.join(home, ".local", "share", "Steam"),
            os.path.join(home, "Library", "Application Support", "Steam"),
        ]
    return [root for root in unique_paths(roots) if os.path.isdir(root)]


def parse_library_folders(text):
    """Library paths listed in a libraryfolders.vdf (new and old Steam formats)."""
    folders = vdf_get(parse_vdf(text), "libraryfolders") or {}
    paths = []
    for name, entry in folders.items():
        if isinstance(entry, dict):
            path = vdf_get(entry, "path")
        else:
            path = entry if name.isdigit() else None
        if path:
            paths.append(path)
    return paths


def steam_library_folders():
    libraries = []
    for root in steam_root_candidates():
        libraries.append(root)
        vdf_path = os.path.join(root, "steamapps", "libraryfolders.vdf")
        if os.path.isfile(vdf_path):
            try:
                libraries += parse_library_folders(read_text_file(vdf_path)[0])
            except OSError:
                pass
    return [library for library in unique_paths(libraries) if os.path.isdir(library)]


def steam_library_game_paths():
    return [os.path.join(library, "steamapps", "common", "Stellaris") for library in steam_library_folders()]


def workshop_content_dirs(app_id=None):
    app_id = app_id or stellaris_id
    dirs = [os.path.join(library, "steamapps", "workshop", "content", app_id) for library in steam_library_folders()]
    return [path for path in dirs if os.path.isdir(path)]


def find_stellaris_in_steam_libraries():
    for path in steam_library_game_paths():
        if os.path.isfile(os.path.join(path, st_confirmation_key)):
            return path
    return None


## MPP folder resolution
def is_mpp_directory(path, expected_id=None):
    """True if 'path' is the MPP mod folder itself (not the Workshop content folder above it)."""
    expected_id = str(expected_id or mod_id)
    if not path or not os.path.isdir(path):
        return False
    descriptor_path = os.path.join(path, "descriptor.mod")
    if os.path.isfile(descriptor_path):
        info = read_descriptor(descriptor_path)
        if info.get("remote_file_id") == expected_id:
            return True
        if info.get("name", "").lower().startswith("more picks"):
            return True
    folder_name = os.path.basename(os.path.normpath(path))
    return folder_name == expected_id and (os.path.isfile(descriptor_path) or os.path.isdir(os.path.join(path, "common")))


def resolve_mpp_directory(path, app_id=None, expected_id=None):
    """
    Accept the MPP folder, '.../content/281990', '.../workshop/content', '.../steamapps/workshop'
    or a Steam library folder, and return the MPP folder itself (or None).
    """
    if not path:
        return None
    app_id = str(app_id or stellaris_id)
    expected_id = str(expected_id or mod_id)
    base = os.path.normpath(path)
    candidates = [
        base,
        os.path.join(base, expected_id),
        os.path.join(base, app_id, expected_id),
        os.path.join(base, "content", app_id, expected_id),
        os.path.join(base, "workshop", "content", app_id, expected_id),
        os.path.join(base, "steamapps", "workshop", "content", app_id, expected_id),
    ]
    for candidate in candidates:
        if is_mpp_directory(candidate, expected_id):
            return candidate
    return None


def find_mpp_in_steam_libraries():
    for content_dir in workshop_content_dirs(stellaris_id):
        found = resolve_mpp_directory(content_dir)
        if found:
            return found
    return None


## Steam Workshop: local manifest + public Web API
def workshop_manifest_path(item_dir, app_id=None):
    """<lib>/steamapps/workshop/content/<app>/<id> -> <lib>/steamapps/workshop/appworkshop_<app>.acf"""
    app_id = app_id or stellaris_id
    workshop_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.normpath(item_dir))))
    return os.path.join(workshop_dir, f"appworkshop_{app_id}.acf")


def _to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_workshop_item_state(acf_text, item_id):
    """Read one item from an appworkshop_<app>.acf text -> {'timeupdated', 'latest_timeupdated', 'needs_update'} or None."""
    root = vdf_get(parse_vdf(acf_text), "AppWorkshop") or {}
    installed = vdf_get(root, "WorkshopItemsInstalled", str(item_id)) or {}
    details = vdf_get(root, "WorkshopItemDetails", str(item_id)) or {}
    if not installed and not details:
        return None
    local = _to_int(vdf_get(installed, "timeupdated")) or _to_int(vdf_get(details, "timeupdated"))
    latest = _to_int(vdf_get(details, "latest_timeupdated"))
    return {
        "timeupdated": local,
        "latest_timeupdated": latest,
        "needs_update": bool(local and latest and latest > local),
    }


def read_workshop_item_state(acf_path, item_id):
    try:
        return parse_workshop_item_state(read_text_file(acf_path)[0], item_id)
    except OSError:
        return None


def parse_workshop_details(payload):
    """Parse a GetPublishedFileDetails response -> {id: {'title', 'time_updated'}} (only found items)."""
    result = {}
    response = (payload or {}).get("response") or {}
    for item in response.get("publishedfiledetails") or []:
        if not isinstance(item, dict) or item.get("result") != 1:
            continue
        file_id = str(item.get("publishedfileid") or "")
        if file_id:
            result[file_id] = {"title": item.get("title"), "time_updated": _to_int(item.get("time_updated"))}
    return result


def fetch_workshop_details(item_ids, timeout=6):
    """Ask Steam's public Web API (no key needed, only the item ids are sent). Returns {} on any failure."""
    ids = [str(item_id) for item_id in item_ids if item_id]
    if not ids:
        return {}
    form = {"itemcount": str(len(ids))}
    for index, item_id in enumerate(ids):
        form[f"publishedfileids[{index}]"] = item_id
    request = urllib.request.Request(
        workshop_api_url,
        data=urllib.parse.urlencode(form).encode("ascii"),
        headers={"User-Agent": f"FlexScript/{flex_ab_v}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception:
        return {}
    return parse_workshop_details(payload)


def workshop_item_status(item_id, item_dir, app_id=None, online=True, fetch=None):
    """
    Compare the local copy of a Workshop item with what Steam knows about.
    Returns {'local', 'steam_latest', 'remote', 'newer', 'online_ok'} (timestamps are Unix seconds).
    """
    status = {"local": None, "steam_latest": None, "remote": None, "newer": False, "online_ok": False}
    if item_dir:
        state = read_workshop_item_state(workshop_manifest_path(item_dir, app_id), item_id)
        if state:
            status["local"] = state["timeupdated"]
            status["steam_latest"] = state["latest_timeupdated"]
    if online:
        details = (fetch or fetch_workshop_details)([item_id]).get(str(item_id))
        if details and details.get("time_updated"):
            status["remote"] = details["time_updated"]
            status["online_ok"] = True
    newest = max([value for value in (status["steam_latest"], status["remote"]) if value] or [0])
    status["newer"] = bool(status["local"] and newest > status["local"])
    return status


def describe_workshop_status(label, status, online_requested=True):
    lines = []
    if not status["local"]:
        lines.append(f"{label}: not found in Steam's Workshop manifest (is it subscribed and downloaded?).")
        if status["remote"]:
            lines.append(f"   Workshop version: {format_timestamp(status['remote'])}.")
        return lines
    newest = max([value for value in (status["steam_latest"], status["remote"]) if value] or [0])
    if status["newer"]:
        lines.append(f"{label}: a NEWER version is on the Steam Workshop (updated {format_timestamp(newest)}; "
                     f"your copy: {format_timestamp(status['local'])}).")
        lines.append("   Let Steam download it (restart Steam if it does not start), then run Flex Script again.")
    else:
        lines.append(f"{label}: up to date (your copy: {format_timestamp(status['local'])}).")
    if online_requested and not status["online_ok"]:
        lines.append("   (Steam Web API not reachable: only Steam's local manifest was checked.)")
    return lines


## Stellaris user folder and mod discovery (used for Stellar Symbiosis)
def user_documents_dir():
    if os.name == "nt":
        try:
            import winreg
            shell_folders = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, shell_folders) as reg_key:
                value, _ = winreg.QueryValueEx(reg_key, "Personal")
                value = os.path.expandvars(value)
                if os.path.isdir(value):
                    return value
        except (ImportError, OSError):
            pass
    return os.path.join(os.path.expanduser("~"), "Documents")


def stellaris_user_directory(game_dir=None):
    """Documents/Paradox Interactive/Stellaris (as declared by gameDataPath in launcher-settings.json)."""
    data_path = read_launcher_settings(game_dir).get("gameDataPath") if game_dir else None
    if data_path:
        data_path = data_path.replace("%USER_DOCUMENTS%", user_documents_dir())
        data_path = data_path.replace("$LINUX_DATA_HOME", os.path.join(os.path.expanduser("~"), ".local", "share"))
        data_path = os.path.normpath(os.path.expandvars(data_path))
        if os.path.isdir(data_path):
            return data_path
    fallback = os.path.join(user_documents_dir(), "Paradox Interactive", "Stellaris")
    return fallback if os.path.isdir(fallback) else None


def discover_mods(user_dir=None, workshop_dirs=(), max_depth=3):
    """
    Find mods in <user_dir>/mod (launcher *.mod files and folders with a descriptor.mod, up to
    max_depth deep, skipping folders that start with '.' or '_') and in Workshop content folders.
    Returns a list of dicts: name, version, supported_version, remote_file_id, path, source, descriptors.
    """
    mods = {}

    def add(mod_path, descriptor_path, source):
        info = read_descriptor(descriptor_path)
        key = os.path.normcase(os.path.normpath(mod_path)) if mod_path else os.path.normcase(descriptor_path)
        entry = mods.get(key)
        if entry is None:
            entry = {"path": mod_path, "source": source, "descriptors": []}
            mods[key] = entry
        entry["descriptors"].append(descriptor_path)
        # A folder's own descriptor.mod is the source of truth; a launcher *.mod only fills gaps.
        own_descriptor = os.path.basename(descriptor_path).lower() == "descriptor.mod"
        for field in ("name", "version", "supported_version", "remote_file_id"):
            if field in info and (own_descriptor or field not in entry):
                entry[field] = info[field]
        if own_descriptor:
            entry["source"] = source

    mod_root = os.path.join(user_dir, "mod") if user_dir else None
    if mod_root and os.path.isdir(mod_root):
        for dirpath, dirnames, filenames in os.walk(mod_root):
            depth = 0 if same_path(dirpath, mod_root) else os.path.relpath(dirpath, mod_root).count(os.sep) + 1
            if depth == 0:
                for file_name in sorted(filenames):
                    if file_name.lower().endswith(".mod"):
                        launcher_file = os.path.join(dirpath, file_name)
                        target = read_descriptor(launcher_file).get("path")
                        if target and not os.path.isabs(target):
                            target = os.path.join(user_dir, target)
                        if target:
                            add(os.path.normpath(target), launcher_file, "launcher")
            elif "descriptor.mod" in filenames:
                add(dirpath, os.path.join(dirpath, "descriptor.mod"), "local")
                dirnames[:] = []
                continue
            dirnames[:] = sorted(d for d in dirnames if not d.startswith((".", "_"))) if depth < max_depth else []

    for content_dir in workshop_dirs or ():
        if not os.path.isdir(content_dir):
            continue
        for entry_name in sorted(os.listdir(content_dir)):
            descriptor_path = os.path.join(content_dir, entry_name, "descriptor.mod")
            if os.path.isfile(descriptor_path):
                add(os.path.join(content_dir, entry_name), descriptor_path, "workshop")

    return list(mods.values())


def find_named_mods(mods, names):
    wanted = {name.strip().lower() for name in ([names] if isinstance(names, str) else names)}
    return [mod for mod in mods if (mod.get("name") or "").strip().lower() in wanted]


def is_symbiosis_folder(path):
    """True for the companion mod's development folder or a folder holding its 'sym_' fingerprint file."""
    if not path:
        return False
    normalized = os.path.normcase(os.path.normpath(path))
    return (normalized.endswith(os.sep + os.path.normcase(symbiosis_folder))
            or os.path.isfile(os.path.join(path, symbiosis_fingerprint)))


def find_symbiosis_mods(mods):
    """The companion mod, by its folder / 'sym_' fingerprint file or any of its names (the name changed twice)."""
    by_name = find_named_mods(mods, symbiosis_known_names)
    by_folder = [mod for mod in mods if mod not in by_name and is_symbiosis_folder(mod.get("path"))]
    return by_name + by_folder


def symbiosis_display_name():
    return (symbiosis_mods[0].get("name") if symbiosis_mods else None) or symbiosis_name


def count_mod_civics(mod_dir):
    """Names of the civics a mod defines in common/governments/civics."""
    civics_dir = os.path.join(mod_dir, "common", "governments", "civics")
    names = []
    if os.path.isdir(civics_dir):
        for file_name in sorted(os.listdir(civics_dir)):
            if file_name.lower().endswith(".txt"):
                try:
                    text = strip_script_comments(read_text_file(os.path.join(civics_dir, file_name))[0])
                except OSError:
                    continue
                names += re.findall(r"^[ \t]*(civic_[A-Za-z0-9_]+)[ \t]*=[ \t]*\{", text, re.MULTILINE)
    return names


def scan_mod_conflicts(other_dir, mpp_dir=None):
    """
    Look for files in another mod that override what MPP overrides: the same defines keys, the same
    species archetypes / trait-point variables, or files with the same name as MPP's.
    Returns a list of human readable descriptions (empty = no conflict).
    """
    conflicts = []
    for sub_dir in (os.path.join("common", "defines"), os.path.join("common", "species_archetypes")):
        other_sub = os.path.join(other_dir, sub_dir)
        if not os.path.isdir(other_sub):
            continue
        mpp_sub = os.path.join(mpp_dir, sub_dir) if mpp_dir else None
        mpp_files = {name.lower() for name in os.listdir(mpp_sub)} if mpp_sub and os.path.isdir(mpp_sub) else set()
        for file_name in sorted(os.listdir(other_sub)):
            if not file_name.lower().endswith(".txt"):
                continue
            relative = os.path.join(sub_dir, file_name).replace("\\", "/")
            try:
                text = strip_script_comments(read_text_file(os.path.join(other_sub, file_name))[0])
            except OSError:
                continue
            if file_name.lower() in mpp_files:
                conflicts.append(f"{relative}: same file name as MPP's, so only one of the two files is used.")
            if sub_dir.endswith("defines"):
                for key in mpp_define_keys:
                    if re.search(r"^[ \t]*%s[ \t]*=" % key, text, re.MULTILINE):
                        conflicts.append(f"{relative}: sets {key}, which MPP also sets.")
            else:
                archetypes = sorted(set(re.findall(r"^[ \t]*([A-Z][A-Z0-9_]*)[ \t]*=[ \t]*\{", text, re.MULTILINE)) & set(mpp_archetypes))
                if archetypes:
                    conflicts.append(f"{relative}: redefines the species archetype(s) {', '.join(archetypes)}, which MPP overrides.")
                variables = [name for name in mpp_species_vars if re.search(r"^[ \t]*@%s[ \t]*=" % name, text, re.MULTILINE)]
                if variables:
                    conflicts.append(f"{relative}: sets @{', @'.join(variables)}, which MPP also sets.")
    return conflicts


## Defines & species archetypes synchronisation (MPP <-> vanilla)
def _script_tokens(text):
    tokens = re.findall(r'"(?:[^"\\]|\\.)*"|[{}=]|#[^\n]*|[^\s{}=#"]+', text or "")
    return [token for token in tokens if not token.startswith("#")]


def parse_define_entries(text):
    """Parse a defines file -> [(block, key, value_text)] for every 'KEY = value' inside a top-level block."""
    tokens = _script_tokens(text)
    entries = []
    index, count = 0, len(tokens)
    while index < count:
        if index + 2 < count and tokens[index + 1] == "=" and tokens[index + 2] == "{":
            block = tokens[index]
            index += 3
            while index < count and tokens[index] != "}":
                if index + 2 < count and tokens[index + 1] == "=" and tokens[index] not in ("{", "}", "="):
                    key = tokens[index]
                    index += 2
                    if tokens[index] == "{":
                        start, depth = index, 0
                        while index < count:
                            if tokens[index] == "{":
                                depth += 1
                            elif tokens[index] == "}":
                                depth -= 1
                            index += 1
                            if depth == 0:
                                break
                        value = " ".join(tokens[start:index])
                    else:
                        value = tokens[index]
                        index += 1
                    entries.append((block, key, value))
                else:
                    index += 1
            index += 1
        else:
            index += 1
    return entries


def index_define_keys(texts):
    """{KEY: block} for every define found in the given vanilla defines texts (first occurrence wins)."""
    index = {}
    for text in texts:
        for block, key, _ in parse_define_entries(text):
            index.setdefault(key, block)
    return index


def set_define_value(text, key, value):
    """Replace the value of 'KEY = value' in place (keeps indentation and comments). Returns (text, found)."""
    pattern = re.compile(r"^([ \t]*%s[ \t]*=[ \t]*)([^\s#{}]+)" % re.escape(key), re.MULTILINE)
    match = pattern.search(text)
    if not match:
        return text, False
    return text[:match.start(2)] + str(value) + text[match.end(2):], True


def parse_scripted_variables(text):
    return dict(re.findall(r"^[ \t]*@([A-Za-z0-9_]+)[ \t]*=[ \t]*([^\s#]+)", text or "", re.MULTILINE))


def set_scripted_variable(text, name, value):
    """Replace the value of '@name = value' in place. Returns (text, found)."""
    pattern = re.compile(r"^([ \t]*@%s[ \t]*=[ \t]*)([^\s#]+)" % re.escape(name), re.MULTILINE)
    match = pattern.search(text)
    if not match:
        return text, False
    return text[:match.start(2)] + str(value) + text[match.end(2):], True


def render_defines(blocks, newline="\n"):
    lines = []
    for block, items in blocks.items():
        if not items:
            continue
        lines.append(f"{block} = {{")
        for key, value in items.items():
            lines.append(f"\t{key} = {value}")
        lines.append("}")
    return newline.join(lines) + newline


def sync_defines_text(vanilla_index, existing_text, values, default_block="NGameplay"):
    """
    Keep MPP's defines override minimal (only the keys MPP sets) and in the block vanilla uses.
    'values' maps KEY -> new value (None = keep the current value). Returns (new_text, notes).
    """
    notes = []
    values = {key: value for key, value in values.items() if value is not None}
    existing_text = existing_text or ""
    entries = parse_define_entries(existing_text)
    current_block = {}
    for block, key, _ in entries:
        current_block.setdefault(key, block)

    for key in list(current_block) + [key for key in values if key not in current_block]:
        if vanilla_index and key not in vanilla_index:
            notes.append(f"{key} was not found in the vanilla defines (renamed or removed by Paradox?).")

    needs_rebuild = any(key not in current_block for key in values)
    for key, block in current_block.items():
        target = vanilla_index.get(key)
        if target and target != block:
            notes.append(f"{key} moved from {block} to {target} in vanilla; MPP's override follows it.")
            needs_rebuild = True

    if not needs_rebuild:
        text = existing_text
        for key, value in values.items():
            text, _ = set_define_value(text, key, value)
        return text, notes

    blocks = {}
    for block, key, value in entries:
        blocks.setdefault(vanilla_index.get(key) or block, {})[key] = value
    for key, value in values.items():
        target = vanilla_index.get(key) or current_block.get(key) or default_block
        for items in blocks.values():
            items.pop(key, None)
        blocks.setdefault(target, {})[key] = str(value)
    newline = "\r\n" if "\r\n" in existing_text else "\n"
    return render_defines(blocks, newline), notes


def sync_species_text(vanilla_text, existing_text, values):
    """
    New MPP species archetypes = the current vanilla file (so its structure always matches the game)
    + MPP's own @variable tweaks that differ from vanilla (e.g. robot trait points)
    + the Flex Script values. 'values' maps variable name (without '@') -> value or None.
    Returns (new_text, notes).
    """
    notes = []
    vanilla_vars = parse_scripted_variables(vanilla_text)
    existing_vars = parse_scripted_variables(existing_text)
    text = vanilla_text
    for name, value in existing_vars.items():
        if values.get(name) is not None:
            continue
        if name not in vanilla_vars:
            notes.append(f"@{name} is no longer in the vanilla species archetypes and was dropped.")
        elif vanilla_vars[name] != value:
            text, _ = set_scripted_variable(text, name, value)
            notes.append(f"Kept MPP's @{name} = {value} (vanilla: {vanilla_vars[name]}).")
    for name, value in values.items():
        if value is None:
            continue
        text, found = set_scripted_variable(text, name, value)
        if not found:
            notes.append(f"@{name} was not found in the vanilla species archetypes (renamed by Paradox?).")
    return text, notes


def backup_files(paths, label="update"):
    """
    Copy files into <Flex Script folder>/fs_backups/<timestamp>-<label>/ before they are overwritten.
    The backups live outside the mod folder, so they are never uploaded to the Workshop.
    Only the newest 'backups_to_keep' backup folders are kept.
    """
    root = os.path.join(application_directory(), backups_folder_name)
    target = os.path.join(root, f"{time.strftime('%Y%m%d-%H%M%S')}-{label}")
    os.makedirs(target, exist_ok=True)
    for path in paths:
        if path and os.path.isfile(path):
            shutil.copy2(path, os.path.join(target, os.path.basename(path)))
    folders = sorted(name for name in os.listdir(root) if os.path.isdir(os.path.join(root, name)))
    for old_folder in folders[:-backups_to_keep]:
        shutil.rmtree(os.path.join(root, old_folder), ignore_errors=True)
    return target


def sync_mpp_files(van_defines, van_species, mod_defines, mod_species, define_values, species_values, make_backup=True):
    """
    Re-sync MPP's defines and species archetypes with the current vanilla files and apply the values.
    - A defines file with its own name (mpp_defines.txt) stays a minimal override of MPP's keys.
    - A defines file named like vanilla's (old MPP layout) replaces vanilla's file, so it stays a full copy.
    - The species archetypes file is always the vanilla file plus MPP's variables.
    Returns (changed_files, notes).
    """
    notes = []
    vanilla_defines_dir = os.path.dirname(van_defines)
    vanilla_define_texts = []
    for file_name in sorted(os.listdir(vanilla_defines_dir)):
        if file_name.lower().endswith(".txt"):
            vanilla_define_texts.append(read_text_file(os.path.join(vanilla_defines_dir, file_name))[0])
    vanilla_index = index_define_keys(vanilla_define_texts)

    old_defines, defines_bom = read_text_file(mod_defines) if os.path.isfile(mod_defines) else ("", False)
    if os.path.basename(mod_defines).lower() == os.path.basename(van_defines).lower():
        new_defines, defines_bom = read_text_file(van_defines)
        for key, value in define_values.items():
            if value is None:
                found = re.search(r"^[ \t]*%s[ \t]*=[ \t]*([^\s#{}]+)" % re.escape(key), old_defines, re.MULTILINE)
                value = found.group(1) if found else None
            if value is not None:
                new_defines, found_key = set_define_value(new_defines, key, value)
                if not found_key:
                    notes.append(f"{key} was not found in the vanilla defines (renamed or removed by Paradox?).")
        notes.append(f"{os.path.basename(mod_defines)} has the same name as the vanilla file, so it is kept as a full copy.")
    else:
        new_defines, define_notes = sync_defines_text(vanilla_index, old_defines, define_values)
        notes += define_notes

    vanilla_species, species_bom = read_text_file(van_species)
    if os.path.isfile(mod_species):
        old_species, species_bom = read_text_file(mod_species)
    else:
        old_species = ""
    new_species, species_notes = sync_species_text(vanilla_species, old_species, species_values)
    notes += species_notes

    pending = [
        (path, new_text, has_bom)
        for path, old_text, new_text, has_bom in (
            (mod_defines, old_defines, new_defines, defines_bom),
            (mod_species, old_species, new_species, species_bom),
        )
        if new_text != old_text
    ]
    if pending and make_backup:
        notes.append(f"Backup of the previous files: {backup_files([path for path, _, _ in pending])}")
    changed = []
    for path, new_text, has_bom in pending:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write_text_file(path, new_text, has_bom)
        changed.append(path)
    return changed, notes


def read_mpp_values(defines_path, species_path):
    """The values currently written in MPP's files: {KEY or var name: value string}."""
    values = {}
    if defines_path and os.path.isfile(defines_path):
        for _, key, value in parse_define_entries(read_text_file(defines_path)[0]):
            if key in mpp_define_keys:
                values.setdefault(key, value)
    if species_path and os.path.isfile(species_path):
        variables = parse_scripted_variables(read_text_file(species_path)[0])
        for name in mpp_species_vars:
            if name in variables:
                values[name] = variables[name]
    return values


###########################################################################################






 ### PATH FINDERS #########################################################################

@with_history
def find_game_folder(history=None):
    """
    # Attempt to find the game directory, workshop content and necessary files
    """
    
    # DECLARE VARS
    global game_directory
    global optional_semi_search
    game_directory = None
    confirmation_file = st_confirmation_key
    searched_subject = st_confirmation_key
    path_conf = None
    optional_semi_search = False


    # Common paths where Steam and Stellaris might be installed
    common_game_paths = generate_game_paths()
    
    
    ## Debug Paths
    if fs_mode == "DEBUG": 
        for game_path in common_game_paths:
            print(f"{game_path}")
    
   
    # Attempt to find the Stellaris directory in common paths
    while True:
        for path in common_game_paths:
            if optional_semi_search:
                break
            if os.path.exists(path):

                path = path_checker("Stellaris", path, confirmation_file)
                if path is None: continue   # Not a Stellaris folder: try the next candidate

                
                while True:
                    game_directory = path
                    
                    print("### FLEX SCRIPT has detected a Stellaris game folder! ###")
                    print(f"\n### At: \"{game_directory}\"")
                    separator_timer(3)
                    
                    ## CALL PRIMARY PATH QUESTION
                    path_conf = primary_path_question("Stellaris installation" ,"You will provide the drive letter where you think Stellaris is installed, and FS will search there", history)

                    if path_conf in p_continue or path_conf == "1":                                                  # Assign automatic folder 
                        return game_directory
                        break
                    
                    elif path_conf in p_semi or path_conf == "2":   # Semi-automatic search
                        game_directory = None
                        optional_semi_search = True
                        break
                    
                    elif path_conf in p_manual or path_conf == "3":                             # Manually apply folder
                        game_directory = insert_path_manually("Stellaris installation", "\"C:/Program Files (x86)/Steam/steamapps/common/Stellaris/\"", "Please ensure you have provided the correct path.", "stellaris.exe")  # 1st var: Content  \\ 2nd var: PATH  \\ 3rd var: Exception error alert  \\ 4th var: confirmation_file which can be Stellaris exe file f.ex.
                        separator_timer(1)
                        if game_directory == "cancel" or game_directory == None:
                            game_directory == None
                            continue
                        
                        return game_directory
                    
                    elif path_conf == "cancel":
                        main_updated()
                    elif path_conf == "help":
                        help_prompt(path_conf, history=history)
                    else: 
                        misspell_exception()
                      
        
        if game_directory is None:
            # If the initial search failed, or it was optionally selected, offer to semi-autonomous search in a specific drive
            separator_timer(0)
            while True:
                if optional_semi_search == False:   # If it failed to automatically search
                    print("### FLEX SCRIPT has failed to find the Stellaris path automatically! ###")
                    separator_timer(2)
                    
                    ## CALL SECONDARY PATH QUESTION
                    prompt = secondary_path_question("Stellaris installation", "You will provide the drive letter where you think Stellaris is installed, and FS will search there", history)
                    
                    if prompt in p_yes or prompt in p_semi or prompt == "1":
                        game_directory = semiautonomous_search_ui("Stellaris game", searched_subject, confirmation_file)
                        if game_directory == "cancel" or game_directory == None:
                            game_directory == None
                            continue
                        return game_directory
                        
                    elif prompt in p_manual or prompt in p_no or prompt in ["other", "2"]:
                        game_directory = insert_path_manually("Stellaris installation", "\"C:/Program Files (x86)/Steam/steamapps/common/Stellaris/\"", "Please ensure you have provided the correct path.", "stellaris.exe")  # 1st var: Content  \\ 2nd var: PATH  \\ 3rd var: Exception error alert  \\ 4th var: confirmation_file which can be Stellaris exe file f.ex.
                        separator_timer(1)
                        if game_directory == "cancel" or game_directory == None:
                            game_directory == None
                            continue
                            
                        return game_directory
                    
                    elif prompt in ["retry", "redo", "go back", "back", "3"]:
                        continue
                    
                    elif prompt in p_cancel:
                        prompt == None
                        continue
                    
                    else:
                        misspell_exception()             
                        
                    
                else:                               # If semiauto was optionally chosen 
                    print("## You have selected semiautonomous Stellaris path search. ##")
                    optional_semi_search = False
                    game_directory = semiautonomous_search_ui("Stellaris", searched_subject, confirmation_file)
                    if game_directory == "cancel" or game_directory == None:
                        game_directory == None
                        continue
                    return game_directory
                
                
    return game_directory

 



@with_history
def find_mod_folder(history=None):
    """
    # Attempt to find the steam stellaris mod directory, workshop content and necessary files
    """
    
    # DECLARE GLOBAL VARS
    global stellaris_id
    global mod_id
    global steam_mods_directory
    global mod_directory
    global optional_semi_search

    
    # DECLARE VARS
    potential_path = None
    mod_directory = None
    confirmation_key = mod_id
    confirmation_folder = os.path.join(stellaris_id, mod_id)  
    path_conf = None
    optional_semi_search = False

    # Common paths where Steam and Stellaris might be installed
    common_mod_paths = generate_mod_paths(stellaris_id, mod_id)
        
    ## Debug Paths
    if fs_mode == "DEBUG": 
        for mod_path in common_mod_paths:
            print(f"{mod_path}")


    # Attempt to find the Stellaris directory in common paths

    while True:
        for path in common_mod_paths:
            if optional_semi_search:
                break
            if os.path.exists(path):

                steam_mods_directory = path_checker("Stellaris MPP Mod folder", path, confirmation_key)
                if steam_mods_directory is None: potential_path = path ; continue   # Keep looking in the other libraries


                while True:
                    mod_directory = os.path.join(steam_mods_directory, confirmation_key)
                    
                    print("### FLEX SCRIPT has detected the Stellaris Mods and MPP Mod folder! ###")
                    print(f"\n### At: \"{mod_directory}\"")
                    separator_timer(3)
                    
                    path_conf = primary_path_question("MPP Mod folder" ,"You will provide the drive letter where Steam is installed, and FS will search for MPP Mod on that drive", history)
                    
                    if path_conf in p_continue or path_conf == "1":                                                  # Assign automatic folder
                        return mod_directory
                    
                    elif path_conf in p_semi or path_conf == "2":   # Semi-automatic search
                        mod_directory = None
                        optional_semi_search = True
                        break
                    
                    elif path_conf in p_manual or path_conf == "3":                             # Manually apply folder                      
                        mod_directory = insert_path_manually("Steamapps -> Workshop -> Content folder", "\"C:/Program Files (x86)/Steam/steamapps/workshop/content/", "Please ensure you have provided the correct \"Steam\" / \"steamapps/\" \"workshop/\" \"content/\" path.\nThis is not to insert the MPP's Mod path directly\nBut to point where the stellaris workshop mods are located.", confirmation_folder).strip()  # 1st var: Content  \\ 2nd var: PATH  \\ 3rd var: Exception error alert  \\ 4th var: confirmation_file which can be Stellaris MPP folder f.ex.
                        separator_timer(1)
                        if mod_directory == "cancel":
                            mod_directory == None
                            continue
                        return mod_directory
                    
                    elif path_conf == "cancel":
                        main_updated()
                    elif path_conf == "help":
                        help_prompt(path_conf, history=history)
                    else: 
                        misspell_exception()
                      
        
        if mod_directory is None:
            # If the initial search failed, or it was optionally selected, offer to semi-autonomous search in a specific drive
            separator_timer(0)
            
            
            
            if potential_path is not None:
                
                print("### FLEX SCRIPT has failed to find the Stellaris MPP Mod path automatically! ###")
                separator_timer(2)
                print("But it found a folder that may have the mods with different IDs.")
                custom_sleep(2)
                
                while True:

                    print(f"\nThis is the path FS has found: \n{potential_path}")
                    print(f"\nIt has no folder named {mod_id}: MPP may not be downloaded yet, or its Workshop ID changed.")


                    prompt = input(
                        f"\n> Enter the ID - If the MPP Workshop ID changed, FS will look for that ID inside {potential_path}."
                        "\n> semi / 1 - Will initiate a semi-autonomous search for the MPP Mod folder."
                        "\n> manual / 2 - Will ask for you to insert the Workshop content folder manually."
                        "\n> retry / 3 - Will retry the fully autonomous search. (only useful if you have changed the Steam folder path)"
                        "\n\n(ID/semi/manual/retry) Answer:  "
                    ).lower().strip()
                    separator_timer(1)

                    prompt = prompt_handler(prompt, history)

                    if prompt.isdigit():
                        found = resolve_mpp_directory(potential_path, expected_id=prompt)
                        if found is None:
                            print(f"### No MPP folder with the ID {prompt} was found in {potential_path}. ###")
                            separator_timer(2)
                            continue

                        print("### FLEX SCRIPT successfully found the MPP Mod folder! ###")
                        separator_timer(2)
                        mod_id = prompt
                        steam_mods_directory = os.path.dirname(found)
                        mod_directory = found
                        return mod_directory

                    elif prompt in p_manual or prompt == "2":
                        mod_directory = insert_path_manually("Steamapps -> Workshop -> Content folder", "\"C:/Program Files (x86)/Steam/steamapps/workshop/content/", "Please ensure you have provided the correct \"Steam\" / \"steamapps/\" \"workshop/\" \"content/\" path.\nThis is not to insert the MPP's Mod path directly\nBut to point where the stellaris workshop mods are located.", confirmation_folder).strip()
                        separator_timer(1)
                        if mod_directory in ("cancel", None, ""):
                            mod_directory = None
                            continue
                        return mod_directory
                    
                    
                    elif prompt in p_yes or prompt in p_continue or prompt in p_semi or prompt == "1":
                        mod_directory = semiautonomous_search_ui("Stellaris MPP Mod", stellaris_id, confirmation_key)
                        separator_timer(1)
                        if mod_directory == "cancel" or mod_directory == None:
                            mod_directory == None
                            continue
                        return mod_directory
                    
                    
                    elif prompt in ["retry", "redo", "go back", "back", "3"]:
                        continue
                    
                    elif prompt in p_cancel:
                        prompt == None
                        continue
                    
                    else:
                        misspell_exception()    
                                
            
            else:
                
                while True:
                    if optional_semi_search == False:   # If it failed to automatically search
                        print("### FLEX SCRIPT has failed to find the Stellaris MPP Mod path automatically! ###")
                        separator_timer(2)

                        ## CALL SECONDARY PATH QUESTION
                        prompt = secondary_path_question("Stellaris MPP Mod", "You will provide the drive letter where Steam is installed, and FS will search for MPP Mod on that drive.", history)
                      
                        if prompt in p_yes or prompt in p_continue or prompt in p_semi or prompt == "1":
                            mod_directory = semiautonomous_search_ui("Stellaris MPP Mod", stellaris_id, confirmation_key)
                            if mod_directory == "cancel" or mod_directory == None:
                                mod_directory == None
                                continue
                            return mod_directory
                            
                        elif prompt in p_manual or prompt in p_no or prompt in ["other", "2"]:
                            mod_directory = insert_path_manually("Steamapps -> Workshop -> Content folder", "\"C:/Program Files (x86)/Steam/steamapps/workshop/content/", "Please ensure you have provided the correct \"Steam\" / \"steamapps/\" \"workshop/\" \"content/\" path.\nThis is not to insert the MPP's Mod path directly\nBut to point where the stellaris workshop mods are located.", confirmation_folder).strip()  # 1st var: Content  \\ 2nd var: PATH  \\ 3rd var: Exception error alert  \\ 4th var: confirmation_file which can be Stellaris MPP folder f.ex.
                            separator_timer(1)
                            if mod_directory == "cancel" or mod_directory == None:
                                mod_directory == None
                                continue                     
                            return mod_directory
                        
                        elif prompt in ["retry", "redo", "go back", "back", "3"]:
                            continue
                        
                        elif prompt in p_cancel:
                            prompt == None
                            continue
                        
                        else:
                            misspell_exception()             
                            
                        
                        
                    else:                               # If semiauto was optionally chosen 
                        print("## You have selected semiautonomous MPP Mod path search. ##")
                        optional_semi_search = False
                        mod_directory = semiautonomous_search_ui("Stellaris MPP Mod", stellaris_id, confirmation_key)
                        if mod_directory == "cancel" or mod_directory == None:
                            mod_directory == None
                            continue
                        
                        return mod_directory
                    
                
    return mod_directory    

    
    

    ## BACKUP CODE
    # if os.path.exists(steam_mods_directory):
    #     # List all game codes in the steam workshop content directory
    #     game_codes = os.listdir(steam_mods_directory)
        
    #     # Check if Stellaris game code exists
    #     if stellaris_id in game_codes:
    #         steam_mods_directory = os.path.join(steam_mods_directory, stellaris_id)
    #         mods = os.listdir(steam_mods_directory)
    #         if mods:  # if there's any mod folder
    #             print("Multiple mods detected. Please ensure you know the mod's specific code.")
    #             for mod in mods:
    #                 print(f"- {mod}")
    #             mod_code = input("Please enter this mod's specific code which should be \"3038118849\". The mod id is the suffix number of it's steam link.\nMod ID: ")
    #             return os.path.join(steam_mods_directory, mod_code)
    
    # # If the initial search failed, offer to search in a specific drive
    # search_drive = input("Failed to find the mod path automatically. Would you like to search a specific drive for the Stellaris installation? (yes/no): ").lower()
    

    # if search_drive == "yes":
    #     drive_letter = input("Enter the drive letter (e.g., D, E, F, etc.): ").upper()
    #     steamapps_path = search_subject_in_drive(drive_letter, "steamapps", descriptor_check=True)
    #     if steamapps_path:
    #         workshop_path = os.path.join(steamapps_path, "workshop", "content", stellaris_id)
    #         if os.path.exists(workshop_path):
    #             mods = os.listdir(workshop_path)
    #             if mods:  # if there's any mod folder
    #                 print("Multiple mods detected. This mod should be code number \"3038118849\". Please ensure you know the mod's specific code.")
    #                 print(", ".join(mods))
    #                 mod_code = input("Enter your mod's specific code: ")
    #                 return os.path.join(workshop_path, mod_code)
    #             else:
    #                 print("There are no mods on your stellaris folder. Please ensure you installed \"More Picks\" mod before running this script.")
    
    # # If all attempts fail, return None
    # return None
    




@with_history
def find_mod_files(mod_directory, history = None):
    
    global defines_name
    global species_arc_name
    global defines_mod_name
    global species_mod_arc_name
    global defines_mod_folder_path
    global species_mod_folder_path
    
    
    if fs_mode == "DEBUG": print(f"DEBUG_mod_files_0:  mod_directory:{mod_directory} // defines_name:{defines_name} // defines_mod_folder_path:{defines_mod_folder_path} // species_mod_folder_path:{species_mod_folder_path} // species_arc_name:{species_arc_name}\n\n")

    if not mod_directory or not os.path.isdir(mod_directory):
        print("The MPP Mod folder is not set, so its files can't be detected.")
        separator_timer(1)
        return None, None

    ## DETECT defines file  (current MPP names first, then a name saved earlier, then the old vanilla-named layout)
    defines_mod_name, defines_mod_folder_path = find_first_matching_file(
        "MPP Mod folder",
        mod_directory,
        build_file_candidates("mpp_defines.txt", defines_mod_name, defines_name, "00_defines.txt")
    )
    if defines_mod_folder_path:
        # Implement logic to assign the mod files
        # defines_mod_folder_path = os.path.join(mod_directory, defines_mod_name)
        if fs_mode == "DEBUG": print(f"DEBUG_mod_files_1:  mod_directory:{mod_directory} // defines_name:{defines_name} // defines_mod_folder_path:{defines_mod_folder_path} // species_mod_folder_path:{species_mod_folder_path} // species_arc_name:{species_arc_name}\n\n")

    
    ## DETECT species archetypes file
    species_mod_arc_name, species_mod_folder_path = find_first_matching_file(
        "MPP Mod folder",
        mod_directory,
        build_file_candidates("mpp_species_archetypes.txt", species_mod_arc_name, species_arc_name, "00_species_archetypes.txt")
    )
    if species_mod_folder_path:
        # Implement logic to assign the mod files
        # species_mod_folder_path = os.path.join(mod_directory, species_mod_arc_name)
        if fs_mode == "DEBUG": print(f"DEBUG_mod_files_2:  mod_directory:{mod_directory} // defines_name:{defines_name} // defines_mod_folder_path:{defines_mod_folder_path} // species_mod_folder_path:{species_mod_folder_path} // species_arc_name:{species_arc_name}\n\n")

    
    if fs_mode == "DEBUG": print(f"DEBUG_mod_files_3:  mod_directory:{mod_directory} // defines_name:{defines_name} // defines_mod_folder_path:{defines_mod_folder_path} // species_mod_folder_path:{species_mod_folder_path} // species_arc_name:{species_arc_name}\n\n")

    

    return defines_mod_folder_path, species_mod_folder_path



@with_history
def find_game_files(game_directory, history = None):
    
    global defines_name
    global species_arc_name
    global defines_van_folder_path
    global species_van_folder_path
    
    
    if fs_mode == "DEBUG": print(f"DEBUG_mod_files_0:  game_directory:{game_directory} // defines_name:{defines_name} // defines_van_folder_path:{defines_van_folder_path} // species_van_folder_path:{species_van_folder_path} // species_arc_name:{species_arc_name}\n\n")

    if not game_directory or not os.path.isdir(game_directory):
        print("The Stellaris installation folder is not set, so the vanilla files can't be detected.")
        separator_timer(1)
        return None, None

    ## DETECT 00_defines.txt  (the usual place first; walking the whole game folder is slow)
    defines_van_folder_path = vanilla_folder_or_search(game_directory, "defines", defines_name)
    if defines_van_folder_path:
        # Implement logic to assign the mod files
        if fs_mode == "DEBUG": print(f"DEBUG_mod_files_1:  game_directory:{game_directory} // defines_name:{defines_name} // defines_van_folder_path:{defines_van_folder_path} // species_van_folder_path:{species_van_folder_path} // species_arc_name:{species_arc_name}\n\n")


    ## DETECT 00_species_archetypes.txt
    species_van_folder_path = vanilla_folder_or_search(game_directory, "species_archetypes", species_arc_name)
    if species_van_folder_path:
        # Implement logic to assign the mod files
        if fs_mode == "DEBUG": print(f"DEBUG_mod_files_2:  game_directory:{game_directory} // defines_name:{defines_name} // defines_van_folder_path:{defines_van_folder_path} // species_van_folder_path:{species_van_folder_path} // species_arc_name:{species_arc_name}\n\n")

    
    if fs_mode == "DEBUG": print(f"DEBUG_mod_files_3:  game_directory:{game_directory} // defines_name:{defines_name} // defines_van_folder_path:{defines_van_folder_path} // species_van_folder_path:{species_van_folder_path} // species_arc_name:{species_arc_name}\n\n")

    

    return defines_van_folder_path, species_van_folder_path




def define_van_files_path():
    # Declare globals
    global defines_van_folder_path
    global species_van_folder_path
    global defines_van_file_path
    global species_van_file_path
    global defines_name
    global species_arc_name
    
    # Paths to the mod files
    defines_van_file_path = os.path.join(defines_van_folder_path, defines_name)
    species_van_file_path = os.path.join(species_van_folder_path, species_arc_name) 
    
    print(f"Assigned defines vanilla file path at: \"{defines_van_file_path}\"")
    print(f"Assigned species vanilla file path at: \"{species_van_file_path}\"")
    separator_timer(2)

    


def define_mod_files_path():
    # Declare globals
    global defines_mod_folder_path
    global species_mod_folder_path
    global defines_mod_file_path
    global species_mod_file_path
    global defines_name
    global species_arc_name
    global defines_mod_name
    global species_mod_arc_name
    
    # Paths to the mod files
    defines_mod_file_path = os.path.join(defines_mod_folder_path, defines_mod_name or defines_name)
    species_mod_file_path = os.path.join(species_mod_folder_path, species_mod_arc_name or species_arc_name)
    
    

    





###########################################################################################    
    








 ### SEARCH ENGINEERS & PATH INJECTORS ####################################################       

@with_history
def semiautonomous_search_ui(subject, searched_subject, confirmation_path, history=None):
   
    ## Declaring vars
    path = None
    global prompt
    global optional_semi_search
    optional_semi_search = True 
   
    
    while True:

            
            ## Confirming the user wants to continue
            separator_timer(0)
            print("### WARNING! ###")
            custom_sleep(1)
            print("\n\n### For your information, this process may take sometime. ###\n")
            custom_sleep(2)
            
            ## Proceed confirmation
            prompt = proceed_confirmation(history)
            if prompt in p_cancel or prompt in p_no:
                return "cancel"
            ###############################
            
            
            separator_timer(1)
            
            print("### INITIATING SEMI-AUTONOMOUS PROCESS ###")
            separator_timer(2)
            print("\n### STEP ONE \nEnter the drive letter\n\n(e.g., C, D, E, F, etc.)")
            # custom_sleep(1)
            drive_letter = input("\nDrive Letter: ").upper().strip()
            separator_timer(1)
            
            
            ## PATH AUTO SEARCH ON DRIVE
            # 'path' has the full file path including the file name
            path = search_subject_in_drive(drive_letter, searched_subject, descriptor_check=True)
            
            
            ## DEBUG 1
            if fs_mode == "DEBUG": print(f"DEBUG1: path:{path} // subject:{subject} // history:{history} // drive_letter:{drive_letter} // optional_semi_search:{optional_semi_search} // confirmation_path:{confirmation_path}")

            
            # Check if a path was found
            if path is not None:
                # If the path is a file, get the directory name
                if os.path.isfile(path):
                    path = os.path.dirname(path)
            
                # Ensure there is a trailing slash
                if not path.endswith(os.sep):
                    path += os.sep
            
            
            ## DEBUG 2
            if fs_mode == "DEBUG": print(f"DEBUG2: path:{path} // subject:{subject} // history:{history} // drive_letter:{drive_letter} // optional_semi_search:{optional_semi_search} // confirmation_path:{confirmation_path}")
 

            
            
            
            try:
                print("### STEP TWO")
                # custom_sleep(1)
                
                print(f"\nSearching for {subject} on the drive {drive_letter}...")
                if fs_mode == "DEBUG": print(f"\nWith the following searched_subject: {searched_subject}\nAnd the following history:{history}")
                
                if path is not None:
                    

                    separator_timer(0)
                    print("### STEP THREE\n")
                    # custom_sleep(1)
                    
                    print(f"Directory of {subject} found at {path}...")
                    separator_timer(2)
                    
                    
                    print("### STEP FOUR\n")
                    # custom_sleep(1)
                    
                    print("Checking for path integrity...")
                    separator_timer(2)
                    
                    path = path_checker(subject, path, confirmation_path)
    
                    print("Thinking...")
                    
                    separator_timer(2)
                    return path
                
                separator_timer(1)
                print("### ERROR: PATH NOT FOUND")
                custom_sleep(1)
                print (f"\nThe SEMI-AUTONOMOUS Process could not find any path related to {subject} on the \"{drive_letter}\" drive")
                separator_timer(3)
                print("Returning...")
                separator_timer(1)
                return None
            
            except:
                separator_timer(1)
                print("### ERROR: PATH ###")
                custom_sleep(1)
                print("\nThere was an error while trying to assign the directory path...")
                custom_sleep(1)
                print("\nTry again or try the manual method.")
                
                return "cancel"

   
     
    
# Method to insert stellaris or mod paths manually   
@with_history                  
def insert_path_manually(subject_var, text_path, text_exception, confirmation_path, history=None):
    """
    Allows the user to manually enter a directory path and retries if the path is invalid.
    """
    separator_timer(0)
    print(f"You chose to insert the {subject_var} path manually...")
    separator_timer(1)

    while True:
        

        print(f"Please, enter the directory path of {subject_var}.")
        path = input(f"\nThe path should look something similar to this: \n{text_path} \n \n\nPath: ").strip()
        path = replace_slashes(path)
        
        
        ## DEBUG 1
        if fs_mode == "DEBUG": print(f"DEBUG1: path:{path} // history:{history} // subject_var:{subject_var} // text_path:{text_path} // text_exception:{text_exception} // confirmation_path:{confirmation_path}")

        
        ## ASKING FOR THE PATH
        ## Prompt handler
        path = prompt_handler(path, history=history)
        if path == "cancel": return "cancel"
        ####################################
        
        
        
        ## DEBUG 2
        if fs_mode == "DEBUG": print(f"DEBUG2: path:{path} // history:{history} // subject_var:{subject_var} // text_path:{text_path} // text_exception:{text_exception} // confirmation_path:{confirmation_path}")

        
        separator_timer(1)
        print(f"The path you have inserted looks like this:\n.\n{path}\n.\n")
        
        
        ## ASKING FOR CONFIRMATION THE PATH
        ## Proceed confirmation
        prompt = proceed_confirmation(history)
        if prompt in p_cancel or prompt in p_no:
            return "cancel"
        ###############################
        
        separator_timer(1)
        
        ## DEBUG 3
        if fs_mode == "DEBUG": print(f"DEBUG3: path:{path} // history:{history} // subject_var:{subject_var} // text_path:{text_path} // text_exception:{text_exception} // confirmation_path:{confirmation_path}")

        
        
        if os.path.exists(path):
            separator_timer(0)
            print("\nThe path you provided has no spelling mistakes and it exists.")
            separator_timer(1)
            
            path = path_checker(subject_var, path, confirmation_path)
            
            ## DEBUG 4
            if fs_mode == "DEBUG": print(f"DEBUG4: path:{path} // history:{history} // subject_var:{subject_var} // text_path:{text_path} // text_exception:{text_exception} // confirmation_path:{confirmation_path}\n\n")

            
            if path is None:
                continue
            else:
                return path
            
        else:
            separator_timer(0)
            print(f"\n{text_exception}")
            separator_timer(1)

        print("The path you provided doesn't exist or is incorrect. \n\nDo you want to try entering the path again or go back in the process?")
        answer = input("\n\n(yes/return):  ").lower().strip()
        
        ## Prompt handler
        answer = prompt_handler(path, "insert_path_manually")
        if answer == "cancel": return "cancel"
        ####################################
        

            
    # Example usage
    # insert_path_manually('game', 'E:/Games/Game/', 'Invalid path. Please try again.', 'game.exe')    





    
###########################################################################################




        

 ### SMART PATH HANDLING & OPERATORS #########################################################


## Check if a path has the content files of folders accordingly to what is supposed to 
def path_checker(subject, path, confirmation_path):
    """
    Check if a path has the content files of folders accordingly to what is supposed to.
    
    Parameters:
    subject (str): The subject name that will appear on the prints.
    path (str): The path it's checking.
    confirmation_path (str): The confirmation key to check if there is this path within the "path".
    
    Returns:
    str: Returns "path" if it succeeds. Otherwise "None".
    """
        
    
    print(f"Checking if the path: \"{path}\" is related to {subject} \nand if it has {confirmation_path} in it")
    separator_timer(2)
    
    if os.path.exists(os.path.join(path, confirmation_path)):
        print(f"\nThe path has {confirmation_path} in it!")
        separator_timer(1)
        print("\nSelecting this path successfully!")
        separator_timer(1)
        return path
    else:
        print("!!! ERROR !!!")
        print(f"\nThe path that was provided has no {confirmation_path} and may not be associated with {subject}.")
        separator_btimer(1,1)
        print("# POSSIBLE ISSUES #")
        custom_sleep(1)
        print("\nEither you entered the wrong path or the folder is faulty.")
        custom_sleep(1)
        print(f"\nCheck your folders again and the path you provided to make sure you're entering the right {subject} folder...")
        separator_btimer(3,1)
        return None
    
## Check if a path has the content files of folders accordingly to what is supposed to 
def path_file_checker(subject, path, confirmation_path):
    print(f"Checking within {path} for {confirmation_path} related to {subject}.")
    separator_timer(2)

    # Check within subdirectories
    for dirpath, dirnames, filenames in os.walk(path):
        if confirmation_path in dirnames or confirmation_path in filenames:
            print(f"\nFound {confirmation_path} within {dirpath}")
            separator_timer(2)
            return dirpath

    # If confirmation_path is not found
    print("!!! ERROR !!!")
    print(f"\nNo {confirmation_path} found in any subdirectories of {path} related to {subject}.")
    separator_btimer(1,1)
    print("\nEither the path is incorrect or the specific file/folder is missing.")
    separator_btimer(3,1)
    return None


def vanilla_folder_or_search(game_dir, common_sub_folder, file_name):
    """Return the folder that holds a vanilla file: <game>/common/<sub folder> if it is there, else search."""
    usual_folder = os.path.join(game_dir, "common", common_sub_folder)
    if os.path.isfile(os.path.join(usual_folder, file_name)):
        print(f"\nFound {file_name} within {usual_folder}")
        separator_timer(1)
        return usual_folder
    return path_file_checker("Stellaris Installation", game_dir, file_name)


def build_file_candidates(*file_names):
    candidates = []
    for file_name in file_names:
        if file_name and file_name not in candidates:
            candidates.append(file_name)
    return candidates


def find_first_matching_file(subject, path, file_names):
    print(f"Checking within {path} for {', '.join(file_names)} related to {subject}.")
    separator_timer(2)

    for file_name in file_names:
        for dirpath, dirnames, filenames in os.walk(path):
            if file_name in filenames:
                print(f"\nFound {file_name} within {dirpath}")
                separator_timer(2)
                return file_name, dirpath

    print("!!! ERROR !!!")
    print(f"\nNone of {', '.join(file_names)} were found in any subdirectories of {path} related to {subject}.")
    separator_btimer(1,1)
    print("\nEither the path is incorrect or the expected file is missing.")
    separator_btimer(3,1)
    return None, None



## Search a path inside a hard drive 
def search_subject_in_drive(drive_letter, search_subject, descriptor_check=True):
    """
    Search for the subject folder in the specified drive.
    """

    # Construct the base path for the drive
    base_path = f"{drive_letter}:/"
    global workshop_mod_key
    
    
    directories_to_skip = ["System Volume Information", "$Recycle.Bin", "Windows", 
                           "AppData", "Users", "Recovery", "Boot", "$WinREAgent",
                           "downloading", "shadercache", "temp"]
    
    
    if fs_mode == "DEBUG": print(f"DEBUG0:  drive_letter:{drive_letter} // search_subject:{search_subject} // stellaris_id:{stellaris_id} // descriptor_check:{descriptor_check}")
    
    # Walk through the directories to find search_subject



    try: 
        for dirpath, dirnames, filenames in os.walk(base_path):
            if any(skip_dir in dirpath for skip_dir in directories_to_skip):
                continue
            
  
            if fs_mode == "DEBUG" and stellaris_id in dirpath: print(f"DEBUG1:  Currently checking: dirpath:{dirpath}")  # Debug print
            # if fs_mode == "DEBUG" and stellaris_id in dirpath: print(f"DEBUG2:  Currently checking: dirname:{dirnames}\n")  # Debug print


            # Check if dirpath ends with the search_subject
            if dirpath.endswith(search_subject):

                return dirpath  # Return the path if conditions are met


            # Check if the directory name matches search_subject
            if search_subject in dirnames:
                potential_path = os.path.join(dirpath, search_subject)
                if workshop_mod_key and workshop_mod_key not in dirpath:
                    continue  # Skip if stellaris_id is not in the path
                descriptor_names = ("descriptor.mod", "descriptor.txt")
                if descriptor_check and not any(os.path.exists(os.path.join(potential_path, name)) for name in descriptor_names):
                    continue  # Skip if a Stellaris descriptor is not found in the directory
                return potential_path  # Return the path if it's a directory

            # Check if the file name matches search_subject
            if search_subject in filenames:
                potential_file_path = os.path.join(dirpath, search_subject)
                return potential_file_path  # Return the path if it's a file


        if fs_mode == "DEBUG" and stellaris_id in dirpath: print(f"DEBUG1:  dirpath: {dirpath} // drive_letter:{drive_letter} // search_subject:{search_subject} // descriptor_check:{descriptor_check}")  # Debug print    
        separator_timer(1)    

    
    except PermissionError:
        # Catch any permission exception that might occur during the os.walk
        separator_timer(0)
        print("### PERMISSION ERROR ###")
        custom_sleep(1)
        print(f"Permission denied: {dirpath}")        
    
    except Exception as e:
        # Catch any exception that might occur during the os.walk
        separator_timer(0)
        print("### EXCEPTION ERROR ###")
        custom_sleep(1)
        print(f"An error occurred while searching for {search_subject}: \n\n{e}")
        separator_timer(2)
        
    return None  # Return None if the search_subject was not found
    




## Generate the paths for stellaris possible folders
def generate_game_paths():
    # List of potential drive letters (C through Z)
    drive_letters = string.ascii_uppercase[2:26]

    # Patterns for game paths under different directories
    game_path_patterns = [
        "/Program Files (x86)/Steam/steamapps/common/Stellaris/",
        "/Program Files/Steam/steamapps/common/Stellaris/",
        "/Steam/steamapps/common/Stellaris/",
        "/Games/Steam/steamapps/common/Stellaris/",
        "/SteamLibrary/steamapps/common/Stellaris/"
    ]

    # Steam's own library list (libraryfolders.vdf) comes first: it also covers custom library folders
    common_game_paths = steam_library_game_paths()

    # Generate full paths for each combination of drive letter and path pattern
    for letter in drive_letters:
        for pattern in game_path_patterns:
            path = f"{letter}:{pattern}"
            common_game_paths.append(path)

    return unique_paths(common_game_paths)

# # Example usage
# common_game_paths = generate_game_paths()
# for path in common_game_paths:
#     if os.path.exists(path):
#         print(f"Stellaris directory found at: {path}")
#         break
# else:
#     print("Stellaris directory not found in common locations.")    


## Generate the paths for steam stellaris mods possible folders
def generate_mod_paths(stellaris_id, mod_id):
    # List of potential drive letters (C through Z)
    drive_letters = string.ascii_uppercase[2:26]

    # The common patterns for Steam workshop mod paths
    # 281990 is the app ID for Stellaris
    # Patterns for mod paths under different directories
    mod_path_patterns = [
        f"/Steam/steamapps/workshop/content/{stellaris_id}/",  # Default Steam installation
        f"/Program Files (x86)/Steam/steamapps/workshop/content/{stellaris_id}/",
        f"/Program Files/Steam/steamapps/workshop/content/{stellaris_id}/",
        f"/Games/Steam/steamapps/workshop/content/{stellaris_id}/",  # Common custom Steam library
        f"/SteamLibrary/steamapps/workshop/content/{stellaris_id}/",  # Default on separate drives
        # Add more custom patterns if you have specific ones in mind
    ]
    # Steam's own library list (libraryfolders.vdf) comes first: it also covers custom library folders
    common_mod_paths = workshop_content_dirs(stellaris_id)

    # Generate full paths for each combination of drive letter and mod path pattern
    for letter in drive_letters:
        for pattern in mod_path_patterns:
            path = f"{letter}:{pattern}"
            common_mod_paths.append(path)

    return unique_paths(common_mod_paths)





    
###########################################################################################




        
        
        
        
        


    
    
        











 ### PROMPT OPERATORS #####################################################################   
    
 

def prompt_handler(prompt, history):        ## This will ask for a prompt and for the name of the method from where it comes from
    prompt_result = reset(prompt)
    if prompt_result is not None:
        return prompt_result

    prompt_result = shutdown(prompt)
    if prompt_result is not None:
        return prompt_result

    prompt_result = cancel_message(prompt)
    if prompt_result is not None:
        return prompt_result

    # if "help_prompt" not in history: prompt_result = help_prompt(prompt)
    prompt_result = help_prompt(prompt)
    if prompt_result is not None:
        return prompt_result

    return prompt  # return the original prompt if none of the handlers matched


def cancel_message(prompt):
    if prompt in p_cancel:
        separator_timer(1)
        print("You have canceled the process")
        separator_btimer(2,1)
        print("Returning...")
        separator_timer(1)
        return "cancel"    
    else:
        return prompt

def reset(prompt):
    if prompt in p_reset:
        separator_timer(1)
        print("### RESETTING! ###")
        separator_timer(2)
        main_updated()
    else:
        return prompt
        
def shutdown(prompt):
    if prompt in p_quit:
        separator_timer(1)
        print("### SHUTTING DOWN! ###")
        separator_timer(1)
        print("### See ya! I hope FLEX SCRIPT helped you!")
        custom_sleep(3)
        sys.exit()
    else:
        return prompt

@with_history      
def help_prompt(prompt, history):
    # First, check if prompt is not None and is a string
    
    global help_parent  # Declare help_parent as global if it's intended to be used outside this function
    
    # Debug print
    if fs_mode == "DEBUG": print(f"Debug: history is {history}")
    
    # Check if history is not None and is a string
    if history and isinstance(history, str):
        help_parent = history.replace("_", " ").title().strip()
        
        
        # Debug print
        if fs_mode == "DEBUG": print(f"Debug: help_parent is set to {help_parent}")
        
        if prompt in print_tut:
            print(tutorial)
            custom_sleep(2)
            ## Proceed confirmation
            prompt = proceed_confirmation(history)
            if prompt in p_cancel or prompt in p_no:
                prompt = "cancel"
                return "cancel"
            ###############################
            separator_timer(1)
            
            prompt == "p_tutorial"
            return prompt 
        
        elif prompt in p_manual or prompt in p_semi:
            return prompt
        
        elif prompt in p_tutorial:
            separator_timer(1)
            print("### CALM DOWN! ###")
            separator_timer(1)
            print("### DID YOU JUST ASK FOR A TUTORIAL? ###")
            separator_timer(1)
            print("### SO THAT'S WHY I'M HERE! ###")
            separator_timer(1)
            print("### LET ME SHOW YOU SMALL TIPS ;) ###")
            separator_timer(1)
            print(tutorial)
            custom_sleep(6)
            
            ## Proceed confirmation
            prompt = proceed_confirmation(history)
            if prompt in p_cancel or prompt in p_no:
                return "cancel"
            ###############################
            separator_timer(1)
            
            return prompt

        elif prompt in p_help:
            separator_timer(1)
            print("### CALM DOWN! ###")
            separator_timer(1)
            print("### DID YOU JUST ASK FOR A HELP? ###")
            separator_timer(1)
            print("### SO THAT'S WHY I'M HERE! ###")
            separator_timer(1)
            print("### LET ME SHOW YOU SMALL TIPS ABOUT THIS MENU ###")
            separator_timer(1)

            # Debug print
            if fs_mode == "DEBUG": print(f"Debug: help_parent is set to {help_parent}")

            help_text = help_texts.get(history, "No specific help available for this menu.")
            # Format and print the help_header here, where it uses the current value of help_parent
            print(help_header.format(help_parent=help_parent))
            print(help_text)
            # Rest of the function...
            
            # Debug print
            if fs_mode == "DEBUG": print(f"Debug: help_parent is set to {help_parent}")

            
            ## Proceed confirmation
            prompt = proceed_confirmation(history)
            if prompt in p_cancel or prompt in p_no:
                return "cancel"
            ###############################
            
            return "help_shown"
        
        else:
            print("### ERROR WHILE TRYING TO CALL FOR HELP ###")
            return prompt
    else:
        help_parent = "Unknown Context"  # Fallback value

    
def proceed_confirmation(history):
    while True:
        # PROCEED CONFIRMATION
        if fs_mode != "SERVER":
            prompt = input('\nDo You Want To Proceed? \n\n(yes/no) Answer: ').lower().strip() 
            
            prompt = prompt_handler(prompt, history)
            
            if prompt in p_continue or prompt in p_yes:
                separator_timer(1)
                return prompt
            
            elif prompt in p_cancel or prompt in p_no:
                separator_timer(0)
                print("### CANCELING THE PROCESS ###")
                separator_timer(1)
                return "cancel"
            
            elif prompt in p_help or prompt in p_tutorial:
                help_prompt(prompt, history=history)
                continue
                
            else:
                separator_timer(0)
                print("Unrecognized input. Please answer with 'yes' or 'no'.")
                separator_timer(1)
        else:
            print_sep("SERVER mode is active. Auto accepting...", 1)
            return "yes"
            


## IF FS DETECTS THE PATH AUTONOMOUSLY
def primary_path_question(subject, semi_description, history):
    
    print(f"Shall we assign that path? Is it the correct {subject} path?")
    if fs_mode != "SERVER":
        path_conf = input(
            "\n> Press Enter / yes / 1 - Will assign this detected path"
            f"\n> semi / 2 - Will initiate a semi-autonomous search for the {subject}. \n  {semi_description}."
            "\n> manual / 3 - Will ask for you to insert the Stellaris Mods path manually."
            "\n\n(yes/semi/manual) Your answer: " 
        ).lower().strip()
    else:
        print_sep("\nSERVER mode is active. Auto accepting...", 1)
        path_conf = "yes"
    separator_timer(1)
    
    path_conf = prompt_handler(path_conf, history)
    
    return path_conf



## IF FS FAILS TO DETECT THE PATH AUTONOMOUSLY 
def secondary_path_question(subject, semi_description, history):
    
    print(f"Would you like to follow a semi-autonomous way starting by searching a specific drive for the {subject} path or do you want to insert it manually?")
    path_conf = input(
        f"\n> semi / 1 - Will initiate a semi-autonomous search for the {subject} folder. \n  {semi_description}."
        "\n> manual / 2 - Will ask for you to insert the path manually."
        "\n> retry / 3 - Will retry the fully autonomous search. \n  (only useful if you have changed installation folder path)"
        "\n\n(semi/manual/retry) Your answer:  " 
    ).lower().strip()
    separator_timer(1)
    
    path_conf = prompt_handler(path_conf, history)
    
    return path_conf



## SUCCEEDED MESSAGE
def assigning_path_suc_message(path):
    print(f"### Successful path registration! \n\n### Assigned at: \"{path}\"")
    separator_timer(2)



## UNSUCCESSFUL MESSAGE
def assigning_path_unc_message(subject):
    print(f"### There was a problem registering {subject} path! \n\n### You can try to register it manually after this process via the menu...")
    print("Or you can ask for help on the steam MPP mod link at: \n\n# https://steamcommunity.com/workshop/filedetails/?id=3038118849")
    separator_timer(3)


## FIRST TIME RUNNING THIS FS?
def first_time_run_prompt():
    global virgin
    if virgin is True:
        print("This is the first time this software is being run on your computer!")
        separator_timer(3)
        print("Or maybe you just deleted the settings file...")
        separator_timer(3)
        print("Or the settings file isn't on the same folder as the .exe FS file...")
        separator_timer(3)
        print("Anyways \"at least it seems\" this is the first time you are running this file, so...")
        separator_timer(4)
        print("Maybe this is a good time for reading some FS tips!")
        separator_timer(2)
        print("Here they are!")        
        separator_timer(2)
        prompt = help_prompt("p_tutorial")
        if prompt in p_cancel or prompt in p_no:
            shutdown("quit")
        
        virgin = False
        return



###########################################################################################













 ### MPP CUSTOMIZATION  ###################################################################
 
 

def set_default_values(mode="vanilla"):
    """
    Return default values based on mode (either "vanilla" or "mod").
    """
    if mode == "vanilla":
        return {
            "ETHOS_MAX_POINTS": 3,
            "GOVERNMENT_CIVIC_POINTS_BASE": 2,
            "machine_trait_points": 1,
            "machine_max_traits": 5,
            "species_trait_points": 2,
            "species_max_traits": 5
        }
    elif mode == "standard":  # standard mode / mod defaults
        return {
            "ETHOS_MAX_POINTS": 5,
            "GOVERNMENT_CIVIC_POINTS_BASE": 5,
            "machine_trait_points": 4,
            "machine_max_traits": 8,
            "species_trait_points": 5,
            "species_max_traits": 8
        }
    elif mode == "beast": # BEAST mode
        return {
            "ETHOS_MAX_POINTS": 6,
            "GOVERNMENT_CIVIC_POINTS_BASE": 6,
            "machine_trait_points": 5,
            "machine_max_traits": 6,
            "species_trait_points": 9,
            "species_max_traits": 8
        }
    else:
        return None




def modify_value_in_file(file_path, key, new_value):
    """
    Set "KEY = value" (defines) or "@variable = value" (species archetypes) in a Paradox script file.
    Only the value changes: indentation, comments, line endings and encoding are kept.
    Returns True if the key was found.
    """
    if new_value is None:
        return False
    text, has_bom = read_text_file(file_path)
    if key.startswith("@"):
        new_text, found = set_scripted_variable(text, key[1:], new_value)
    else:
        new_text, found = set_define_value(text, key, new_value)
    if not found:
        print(f"Warning: '{key}' was not found in {file_path}; that value was not changed.")
        return False
    if new_text != text:
        write_text_file(file_path, new_text, has_bom)
    return True



def write_mpp_defines(file_path, ethos, civics):
    """
    Write only the defines MPP changes. Stellaris merges defines per key.
    Uses the block vanilla keeps each key in; a defines file named like vanilla's
    (old MPP layout, it replaces the game's file) only gets its values changed.
    """
    values = {"ETHOS_MAX_POINTS": ethos, "GOVERNMENT_CIVIC_POINTS_BASE": civics}
    if defines_van_file_path and os.path.basename(file_path).lower() == os.path.basename(defines_van_file_path).lower():
        for key, value in values.items():
            modify_value_in_file(file_path, key, value)
        return
    vanilla_index = {}
    if defines_van_file_path and os.path.isfile(defines_van_file_path):
        vanilla_dir = os.path.dirname(defines_van_file_path)
        vanilla_index = index_define_keys(read_text_file(os.path.join(vanilla_dir, name))[0]
                                          for name in sorted(os.listdir(vanilla_dir)) if name.lower().endswith(".txt"))
    existing, has_bom = read_text_file(file_path) if os.path.isfile(file_path) else ("", False)
    text, notes = sync_defines_text(vanilla_index, existing, values)
    for note in notes:
        print(f" - {note}")
    if text != existing:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        write_text_file(file_path, text, has_bom)



def modify_mod_files_with_defaults(mode):
    """
    Update the mod files with default values based on mode.
    """
    
    
    
    define_mod_files_path()
    values = set_default_values(mode)
    assign_custom_mpp_vars(mode)
    
    # Modify 00_defines.txt
    write_mpp_defines(defines_mod_file_path, values["ETHOS_MAX_POINTS"], values["GOVERNMENT_CIVIC_POINTS_BASE"])
    
    # Modify 00_species_archetypes.txt
    modify_value_in_file(species_mod_file_path, "@machine_trait_points", values["machine_trait_points"])
    modify_value_in_file(species_mod_file_path, "@machine_max_traits", values["machine_max_traits"])
    modify_value_in_file(species_mod_file_path, "@species_trait_points", values["species_trait_points"])
    modify_value_in_file(species_mod_file_path, "@species_max_traits", values["species_max_traits"])
    
    separator_timer(1)
    print(f"MPP Mod files have been modified with the {mode} preset!")
    separator_timer(1)



def modify_mod_files_custom():
    """
    Modify the mod files based on user's custom input.
    """
    # # Paths to the mod files
    # defines_path = os.path.join(mod_path, "common", "defines", "00_defines.txt")
    # species_path = os.path.join(mod_path, "common", "species_archetypes", "00_species_archetypes.txt")
    
    global ethos_max_points, civic_points_base, machine_trait_points
    global machine_max_traits, species_trait_points, species_max_traits

    define_mod_files_path()

    # Gather user input for customization
    civic_hint = symbiosis_civic_hint(civic_points_base or set_default_values("standard")["GOVERNMENT_CIVIC_POINTS_BASE"])
    ethos_max_points = ask_whole_number("Enter number of ETHOS_MAX_POINTS (vanilla is 3).\n\nValue: ")
    civic_points_base = ask_whole_number("\nEnter number of GOVERNMENT_CIVIC_POINTS_BASE (vanilla is 2)."
                                         + (f"\n{civic_hint}" if civic_hint else "") + "\n\nValue: ")
    machine_trait_points = ask_whole_number("\nEnter number of machine_trait_points (vanilla is 1).\n\nValue: ")
    machine_max_traits = ask_whole_number("\nEnter number of machine_max_traits (vanilla is 5).\n\nValue: ")
    species_trait_points = ask_whole_number("\nEnter number of species_trait_points (vanilla is 2).\n\nValue: ")
    species_max_traits = ask_whole_number("\nEnter number of species_max_traits (vanilla is 5).\n\nValue: ")
    
    # Modify 00_defines.txt
    write_mpp_defines(defines_mod_file_path, ethos_max_points, civic_points_base)
    
    # Modify 00_species_archetypes.txt
    modify_value_in_file(species_mod_file_path, "@machine_trait_points", machine_trait_points)
    modify_value_in_file(species_mod_file_path, "@machine_max_traits", machine_max_traits)
    modify_value_in_file(species_mod_file_path, "@species_trait_points", species_trait_points)
    modify_value_in_file(species_mod_file_path, "@species_max_traits", species_max_traits)
    
    separator_timer(1)
    print("Mod files modified with custom values successfully!")
    separator_timer(2)
    if virgin:
        print("You can now share the settings file with your friends!")
        separator_timer(2)
        print("But if you are creating a server, prepare this flexScript turning it into: SERVER MODE.")
        separator_timer(3)
        print("You can do it on the Flex Script Menu...")
        separator_timer(2)
    
    
## Assign mod custom variables to their actual global variables
def assign_custom_mpp_vars(mode):
     
    global defines_van_file_path, species_van_file_path
    global defines_mod_file_path, species_mod_file_path
    global defines_van_folder_path, species_van_folder_path
    global defines_mod_folder_path, species_mod_folder_path
    global ethos_max_points, civic_points_base, machine_trait_points
    global machine_max_traits, species_trait_points, species_max_traits
    
    values = set_default_values(mode)
    if values != None:
        ethos_max_points     =  values["ETHOS_MAX_POINTS"]
        civic_points_base    =  values["GOVERNMENT_CIVIC_POINTS_BASE"]
        machine_trait_points =  values["machine_trait_points"]
        machine_max_traits   =  values["machine_max_traits"]
        species_trait_points =  values["species_trait_points"]
        species_max_traits   =  values["species_max_traits"]
    else:
        print("### ERROR VARIABLES REGISTER\n\nSomething went wrong while assigning the custom values to the variables...")
        separator_timer(3)
        print("Returning...")
        separator_timer(1)
        return None

    
    
    

def display_customization_header():
    print("\n#####################################################")
    print("#            Stellaris MPP Mod Customization        #")
    print("#####################################################\n")
    print("This menu allows you to customize various aspects of the Stellaris MPP mod.")
    print("You can choose 'vanilla' for default game settings, 'standard' for mod default presets,")
    print("'custom' to manually enter your preferred settings, 'reset' to attempt loading")
    print("the saved settings (if possible) and 'return' to cancel and skip this step.")
    print("\nPlease note that choosing 'custom' will prompt you to input values for each setting.")
    print("Refer to the displayed tables for Vanilla and Standard values as a guide.")
    print("\n")

    
def display_values_table():
    # Printed from set_default_values(), so the table always shows exactly what each preset applies
    titles = (("vanilla", "Vanilla Values:"),
              ("standard", "\nStandard (Mod Default Preset) Values:"),
              ("beast", "\nBEAST (Mod Default Preset) Values:"))
    for mode, title in titles:
        values = set_default_values(mode)
        print(title)
        print(f"- ETHOS_MAX_POINTS: {values['ETHOS_MAX_POINTS']}")
        print(f"- GOVERNMENT_CIVIC_POINTS_BASE: {values['GOVERNMENT_CIVIC_POINTS_BASE']}")
        print(f"- Machine Trait Points: {values['machine_trait_points']}")
        print(f"- Biological Trait Points: {values['species_trait_points']}")
        print(f"- Max Machine Traits: {values['machine_max_traits']}")
        print(f"- Max Biological Traits: {values['species_max_traits']}")

    civic_hint = symbiosis_civic_hint(civic_points_base or set_default_values("standard")["GOVERNMENT_CIVIC_POINTS_BASE"])
    if civic_hint:
        print(f"\n{civic_hint}")


def ask_whole_number(prompt_text, minimum=0):
    """Ask until the user types a whole number >= minimum."""
    while True:
        raw_value = input(prompt_text).strip()
        try:
            value = int(raw_value)
            if value >= minimum:
                return value
        except ValueError:
            pass
        print(f"Please enter a whole number ({minimum} or more).")


def symbiosis_civic_hint(current_civic_points):
    """Suggestion shown in the customization menu when Stellar Symbiosis is installed."""
    if not symbiosis_mods:
        return None
    civics = []
    for mod in symbiosis_mods:
        civics = civics or count_mod_civics(mod["path"])
    civic_text = f"{len(civics)} new civics" if civics else "new civics"
    try:
        suggestion = int(current_civic_points) + 1
    except (TypeError, ValueError):
        suggestion = None
    hint = (f"TIP: {symbiosis_display_name()} is installed and adds {civic_text} (e.g. Corporate Security State). "
            "Consider +1 GOVERNMENT_CIVIC_POINTS_BASE")
    return hint + (f" (e.g. {current_civic_points} -> {suggestion})." if suggestion else ".")

    
    

####################################################################################










### LOADING AND SAVING METHODS  ####################################################


def settings_file_path():
    """fs_settings.json always lives next to flexScript.exe / flexScript.py (also when started from elsewhere)."""
    return os.path.join(application_directory(), "fs_settings.json")


## Saving...
def save_settings(verbose=True):
    global flex_v
    flex_v = flex_ab_v   # The file is (re)written in this version's format
    settings = {
        "stellaris_id": stellaris_id,
        "mod_id": mod_id,
        "flex_v": flex_v,
        "mod_v": mod_v,
        "fs_designed_to_stellaris_v": stellaris_v,
        "defines_name": defines_name,
        "species_arc_name": species_arc_name,
        "defines_mod_name": defines_mod_name,
        "species_mod_arc_name": species_mod_arc_name,
        "game_directory": game_directory,
        "steam_mods_directory": steam_mods_directory,
        "mod_directory": mod_directory,
        "defines_van_file_path": defines_van_file_path,
        "species_van_file_path": species_van_file_path,
        "defines_mod_file_path": defines_mod_file_path,
        "species_mod_file_path": species_mod_file_path,
        "defines_van_folder_path": defines_van_folder_path,
        "species_van_folder_path": species_van_folder_path,
        "defines_mod_folder_path": defines_mod_folder_path,
        "species_mod_folder_path": species_mod_folder_path,
        "fs_mode": fs_mode,
        "previous_fs_mode": previous_fs_mode,
        "auto_update_enabled": auto_update_enabled,
        "ethos_max_points": ethos_max_points,
        "civic_points_base": civic_points_base,
        "machine_trait_points": machine_trait_points,
        "machine_max_traits": machine_max_traits,
        "species_trait_points": species_trait_points,
        "species_max_traits": species_max_traits,
        "virgin": virgin,
        # Added in v2.2.0 (older Flex Script versions simply ignore these keys)
        "last_seen_stellaris_v": last_seen_stellaris_v,
        "auto_update_on_game_change": auto_update_on_game_change,
        "check_workshop_updates": check_workshop_updates,
        "mpp_local_timeupdated": mpp_local_timeupdated,
        "symbiosis_directory": symbiosis_directory
    }

    path = settings_file_path()
    tmp_path = path + ".fstmp"
    with open(tmp_path, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=4)
    os.replace(tmp_path, path)

    if verbose:
        separator_timer(0)
        print("Settings saved successfully!")
        separator_timer(2)


def _settings_int(value):
    """Customization values must be whole numbers; anything else counts as 'not set'."""
    if isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


## Loading...
def load_settings(verbose=True):
    global stellaris_id, mod_id, fs_set_st_v, flex_v, mod_v
    global game_directory, steam_mods_directory, mod_directory
    global defines_van_file_path, species_van_file_path
    global defines_mod_file_path, species_mod_file_path
    global defines_van_folder_path, species_van_folder_path
    global defines_mod_folder_path, species_mod_folder_path
    global fs_mode, previous_fs_mode, virgin, defines_name, species_arc_name
    global defines_mod_name, species_mod_arc_name
    global auto_update_enabled
    global ethos_max_points, civic_points_base, machine_trait_points
    global machine_max_traits, species_trait_points, species_max_traits
    global last_seen_stellaris_v, auto_update_on_game_change, check_workshop_updates
    global mpp_local_timeupdated, symbiosis_directory

    global flex_ab_v

    try:
        with open(settings_file_path(), 'r', encoding='utf-8-sig') as f:
            settings = json.load(f)
        if not isinstance(settings, dict):
            raise ValueError("fs_settings.json does not contain a JSON object")

        # Missing keys keep this version's defaults instead of becoming None
        stellaris_id = str(settings.get("stellaris_id") or stellaris_id)
        mod_id = str(settings.get("mod_id") or mod_id)
        flex_v = settings.get("flex_v") or flex_ab_v
        mod_v = settings.get("mod_v") or mod_v
        fs_set_st_v = settings.get("fs_designed_to_stellaris_v")
        defines_name = settings.get("defines_name") or defines_name
        species_arc_name = settings.get("species_arc_name") or species_arc_name
        defines_mod_name = settings.get("defines_mod_name")
        species_mod_arc_name = settings.get("species_mod_arc_name")
        game_directory = settings.get("game_directory")
        steam_mods_directory = settings.get("steam_mods_directory")
        mod_directory = settings.get("mod_directory")
        defines_van_file_path = settings.get("defines_van_file_path")
        species_van_file_path = settings.get("species_van_file_path")
        defines_mod_file_path = settings.get("defines_mod_file_path")
        species_mod_file_path = settings.get("species_mod_file_path")
        defines_van_folder_path = settings.get("defines_van_folder_path")
        species_van_folder_path = settings.get("species_van_folder_path")
        defines_mod_folder_path = settings.get("defines_mod_folder_path")
        species_mod_folder_path = settings.get("species_mod_folder_path")
        fs_mode = settings.get("fs_mode") if settings.get("fs_mode") in valid_fs_modes else "NORMAL"
        auto_update_enabled = bool(settings.get("auto_update_enabled", False))
        previous_fs_mode = settings.get("previous_fs_mode") if settings.get("previous_fs_mode") in valid_fs_modes else "NORMAL"
        ethos_max_points = _settings_int(settings.get("ethos_max_points"))
        civic_points_base = _settings_int(settings.get("civic_points_base"))
        machine_trait_points = _settings_int(settings.get("machine_trait_points"))
        machine_max_traits = _settings_int(settings.get("machine_max_traits"))
        species_trait_points = _settings_int(settings.get("species_trait_points"))
        species_max_traits = _settings_int(settings.get("species_max_traits"))
        virgin = bool(settings.get("virgin", False))
        last_seen_stellaris_v = settings.get("last_seen_stellaris_v")
        auto_update_on_game_change = bool(settings.get("auto_update_on_game_change", True))
        check_workshop_updates = bool(settings.get("check_workshop_updates", True))
        mpp_local_timeupdated = _settings_int(settings.get("mpp_local_timeupdated"))
        symbiosis_directory = settings.get("symbiosis_directory") or None

        if flex_ab_v != flex_v and verbose:
            print_sep("## NOTE: THESE SETTINGS WERE SAVED BY ANOTHER FS VERSION", 2)
            print(f"The fs_settings.json file you have was saved by Flex Script v{flex_v}.")
            print(f"This Flex Script is version {flex_ab_v}; the file will be upgraded the next time it is saved.")
        return True

    except FileNotFoundError:
        # File doesn't exist, settings will remain at their default values
        return False
    except (ValueError, OSError) as error:
        print(f"Error reading the settings file. It might be corrupted.\n{error}")
        if verbose:
            separator_timer(2)
        return False


def is_settings_present():
    global fs_settings_present

    # The settings file lives next to the executable / script (see settings_file_path)
    fs_settings_present = os.path.isfile(settings_file_path())

    


## Verify loading paths...
def verify_loading_paths(subject, path, confirmation_path):
    
    print(f"Verifying if {subject} path was loaded correctly...")
    separator_timer(1)
    
    if path:
        path = path_checker(subject, path, confirmation_path)
        
        if path is not None:
            print(f"{subject} path was successfully loaded...")
            separator_timer(1)
            return path
    
    print(f"Due to a failure loading the {subject} data, \nFS has to start the PATH DETECTION PROCESS....")
    
    ## DEBUG
    if fs_mode == "DEBUG": print(f"DEBUG_verify_loading_paths:  subject:{subject} // path:{path} // confirmation_path:{confirmation_path}")
    
    separator_timer(2)
    return None
        

def check_if_any_custom_is_none():

    # Call globals
    global is_any_custom_none
    global ethos_max_points
    global civic_points_base 
    global machine_trait_points 
    global machine_max_traits
    global species_trait_points
    global species_max_traits
    
    is_any_custom_zero = False
    
    # Check if any variable is None
    variables = [ethos_max_points, civic_points_base, machine_trait_points, machine_max_traits, species_trait_points, species_max_traits]
    
    for var in variables:
        if fs_mode == "DEBUG": print(f"DEBUG_check_if_any_custom_is_none:  custom_var:{var}")
    
    is_any_custom_none = any(var is None for var in variables)
    is_any_custom_zero = any(var == 0 for var in variables)
    
    # Zero is a valid custom value (ask_whole_number accepts it), so only missing values restart the customization
    
    if is_any_custom_none or is_any_custom_zero:
        if fs_mode == "DEBUG": print("DEBUG:  At least one variable is None or Zero")
    else:
        if fs_mode == "DEBUG": print("DEBUG:  No variables are None or Zero")


####################################################################################






### MENU HELPER METHODS  ############################################################

def change_fs_mode():
    global fs_mode
    separator_timer(1)
    print("\n##############################################")
    print("#        Flex Script Settings: Mode          #")
    print("##############################################\n")
    print("\nCurrent FS Mode:", fs_mode)
    print(
        "\n> NORMAL - This was the mode intended for FS to run."
        "\n           (so you can read everything step by step, and pay attention)"
        "\n> FAST   - A quicker mode that will show messages a bit faster"
        "\n> RUSH   - This mode will skip every FS 'separator' time delay."
        "\n> DEBUG  - The developer mode. It's actually RUSH with DEBUG messages."
        "\n> SERVER - Server mode to prepare this FS and Settings file to share with your friends."
        "\n            -> This helps making the process cleaner and quicker."
        "\n                You setup the settings, prepare server and share."
        "\n                Ask your friends to run FS with settings files on the same location."
        "\n                As this is a manual option, you should go back and toggle the \"auto-update\" feature."
        "\n                (It's recommended just to go back to Flex Script Menu and chose \"SERVER MODE\"')."
        )
    while True:
        new_mode = input("\n\nEnter new mode (NORMAL, FAST, RUSH, DEBUG, SERVER).\n\nNew FS mode: ").upper()
        separator_timer(1)
        if new_mode in ["NORMAL", "FAST", "RUSH", "DEBUG", "SERVER"]:
            fs_mode = new_mode
            print("Flex Script mode updated to:", fs_mode)
            break
        elif new_mode in p_cancel or new_mode in p_no:
            print("Returning...")
            separator_timer(1)
            return
        else:
            print("Invalid mode. Please enter a valid mode.")
    separator_timer(2)
    # The settings menu loop shows itself again after this returns


def update_stellaris_id():
    global stellaris_id
    print("\nCurrent Stellaris Game ID:", stellaris_id)
    new_id = input("Enter new Stellaris Game ID (empty keeps the current one): ").strip()
    if new_id.isdigit():
        stellaris_id = new_id
        print("Stellaris Game ID updated to:", stellaris_id)
    else:
        print("Stellaris Game ID not changed (IDs are numbers only).")


def update_mod_id():
    global mod_id
    print("\nCurrent Mod ID:", mod_id)
    new_id = input("Enter new Mod ID (empty keeps the current one): ").strip()
    if new_id.isdigit():
        mod_id = new_id
        print("Mod ID updated to:", mod_id)
    else:
        print("Mod ID not changed (IDs are numbers only).")


def toggle_auto_update():
    global auto_update_enabled
    print("\nAuto-Update is currently", "Enabled" if auto_update_enabled else "Disabled")
    choice = input("Do you want to toggle Auto-Update? (yes/no): ").lower().strip()
    if choice in p_yes:
        auto_update_enabled = not auto_update_enabled
        print("Auto-Update", "Enabled" if auto_update_enabled else "Disabled")
        save_settings()


def toggle_setting(label, current_value):
    """Ask whether to flip an on/off setting. Returns the (possibly new) value."""
    print(f"\n{label} is currently", "Enabled" if current_value else "Disabled")
    choice = input("Do you want to toggle it? (yes/no): ").lower().strip()
    if choice in p_yes:
        current_value = not current_value
        print(label, "Enabled" if current_value else "Disabled")
    return current_value


def update_symbiosis_directory():
    global symbiosis_directory
    print(f"\nFlex Script finds {symbiosis_name} automatically: by its name (also the old"
          f" \"Stellar Symbiosis\") or by its {symbiosis_fingerprint} file.")
    print(f"Current manual folder: {symbiosis_directory or 'none (automatic detection)'}")
    new_path = input("Enter the folder that holds its descriptor.mod (empty = automatic detection): ").strip().strip('"')
    if not new_path:
        symbiosis_directory = None
        print("Using automatic detection.")
    elif os.path.isfile(os.path.join(new_path, "descriptor.mod")):
        symbiosis_directory = replace_slashes(new_path)
        print(f"{symbiosis_name} folder set to: {symbiosis_directory}")
    else:
        print("That folder has no descriptor.mod; nothing changed.")
        return
    save_settings()


def current_define_values():
    return {"ETHOS_MAX_POINTS": ethos_max_points, "GOVERNMENT_CIVIC_POINTS_BASE": civic_points_base}


def current_species_values():
    return {
        "machine_trait_points": machine_trait_points,
        "machine_max_traits": machine_max_traits,
        "species_trait_points": species_trait_points,
        "species_max_traits": species_max_traits,
    }


def update_mod_files(confirm=True):
    """
    Re-sync MPP's defines / species archetypes files with the current vanilla files and apply the
    Flex Script values. Returns True when the files are up to date.
    """
    global mod_update_ready
    print_sep("### Updating Mod Files ###", 2)

    if confirm and not auto_update_enabled:
        print("This process rebuilds MPP's override files from the current Stellaris files:"
              f"\n- '{species_arc_name}' is copied from the game and gets MPP's trait points/max traits"
              "\n  (MPP's other tweaks, such as robot trait points, are kept);"
              "\n- MPP's defines override keeps only the keys MPP changes (ethics and civic points),"
              "\n  checked against the current vanilla defines."
              "\nThen the values you've customized through Flex Script are applied."
              f"\nThe previous files are backed up in the '{backups_folder_name}' folder next to Flex Script."
              "\n\nAre you sure you want to continue?"
              "\n\n")
        if proceed_confirmation(history=None) == "cancel":
            print_sep("Update cancelled. No files were changed.", 1)
            return False
        separator_timer(2)

    # Check if the necessary file paths are available
    if not all([defines_van_file_path, species_van_file_path, defines_mod_file_path, species_mod_file_path]):
        print_sep("Error: Necessary file paths are not set.", 2)
        separator_timer(1)
        return False

    # Check if vanilla files exist
    if not os.path.exists(defines_van_file_path) or not os.path.exists(species_van_file_path):
        print_sep("Error: Vanilla files not found.", 2)
        separator_timer(1)
        return False

    try:
        changed, notes = sync_mpp_files(
            defines_van_file_path, species_van_file_path,
            defines_mod_file_path, species_mod_file_path,
            current_define_values(), current_species_values(),
        )
        for note in notes:
            print(f" - {note}")
        if changed:
            print_sep("Mod files re-synced with vanilla and updated with the current customization values:\n  "
                      + "\n  ".join(changed), 2)
        else:
            print_sep("Mod files were already in sync with vanilla and your customization values.", 2)
        mod_update_ready = True
        return True

    except Exception as e:
        print(f"An error occurred while updating mod files: {e}")
        separator_timer(2)
        return False


def application_directory():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def read_workshop_text_file(file_name, fallback):
    file_path = os.path.join(application_directory(), file_name)
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as text_file:
            return text_file.read().strip()
    return fallback.strip()


def write_vdf_multiline_value(lines, key, value):
    value = value.replace('"', "'")
    value_lines = value.splitlines() or [""]
    lines.append(f'\t"{key}" "{value_lines[0]}')
    lines.extend(value_lines[1:])
    lines.append('"')


def steamcmd_path_value(path):
    return path.replace("\\", "/")


def write_workshop_build_vdf(vdf_path, description, changenote):
    preview_file = os.path.join(mod_directory or "", "thumbnail.png")
    content_folder = steamcmd_path_value(mod_directory or "")
    preview_file = steamcmd_path_value(preview_file) if os.path.exists(preview_file) else ""
    lines = [
        '"workshopitem"',
        "{",
        f'\t"appid" "{stellaris_id}"',
        f'\t"publishedfileid" "{mod_id}"',
        f'\t"contentfolder" "{content_folder}"',
        f'\t"previewfile" "{preview_file}"',
        '\t"visibility" "0"',
        f'\t"title" "{workshop_title}"',
    ]
    write_vdf_multiline_value(lines, "description", description)
    write_vdf_multiline_value(lines, "changenote", changenote)
    lines.append("}")

    with open(vdf_path, "w", encoding="utf-8") as vdf_file:
        vdf_file.write("\n".join(lines) + "\n")


def upload_mod_to_steam():
    global mod_update_ready, stellaris_id, mod_id, mod_directory

    if not mod_update_ready:
        print_sep("Mod files must be updated before uploading to Steam.", 2)
        return

    print_sep("### Uploading Mod to Steam ###", 2)

    # Safety: the content folder must be the MPP folder itself. Uploading the Workshop "content/281990"
    # folder above it would push every subscribed mod into MPP's Workshop item.
    if not is_mpp_directory(mod_directory):
        resolved = resolve_mpp_directory(mod_directory)
        if resolved is None:
            print_sep(f"Upload stopped: \"{mod_directory}\" is not the MPP mod folder "
                      f"(it needs a descriptor.mod with remote_file_id=\"{mod_id}\").", 3)
            return
        mod_directory = resolved

    # Safety: show which values are about to be published
    published_values = read_mpp_values(defines_mod_file_path, species_mod_file_path)
    standard = set_default_values("standard")
    standard_values = {
        "ETHOS_MAX_POINTS": standard["ETHOS_MAX_POINTS"],
        "GOVERNMENT_CIVIC_POINTS_BASE": standard["GOVERNMENT_CIVIC_POINTS_BASE"],
        "machine_trait_points": standard["machine_trait_points"],
        "machine_max_traits": standard["machine_max_traits"],
        "species_trait_points": standard["species_trait_points"],
        "species_max_traits": standard["species_max_traits"],
    }
    print(f"Content folder: {mod_directory}")
    print("Values in the files that will be uploaded:")
    for key, standard_value in standard_values.items():
        value = published_values.get(key, "?")
        marker = "" if str(value) == str(standard_value) else f"   <- 'standard' preset is {standard_value}"
        print(f"  {key} = {value}{marker}")
    if any(str(published_values.get(key)) != str(value) for key, value in standard_values.items()):
        print("\nWARNING: these are not the 'standard' preset values that MPP is usually published with.")
    if proceed_confirmation(history=None) == "cancel":
        print_sep("Upload cancelled.", 1)
        return

    steam_user = os.environ.get("STEAM_USERNAME") or input("Enter Steam username: ").strip()
    if not steam_user:
        print_sep("Steam username is required before uploading.", 2)
        return

    game_support = supported_version_for(read_game_version(game_directory)) or f"v{stellaris_v}"
    description = read_workshop_text_file(
        workshop_description_name,
        "Updated for the current Stellaris version via Flex Script."
    )
    changenote = read_workshop_text_file(
        workshop_changenote_name,
        f"Updated for Stellaris {game_support} and refreshed species archetype overrides."
    )
    vdf_path = os.path.join(application_directory(), "workshop_build.vdf")
    steamcmd_path = os.environ.get("STEAMCMD_PATH", "steamcmd")

    try:
        write_workshop_build_vdf(vdf_path, description, changenote)

        subprocess.run(
            [
                steamcmd_path,
                "+login",
                steam_user,
                "+workshop_build_item",
                vdf_path,
                "+quit",
            ],
            check=True,
        )
        print_sep("Steam upload complete.", 2)
    except FileNotFoundError:
        print_sep("steamcmd not found. Please install SteamCMD and ensure it is in PATH, or set STEAMCMD_PATH.", 2)
    except subprocess.CalledProcessError as e:
        print(f"Steam upload failed: {e}")

def prepare_for_server_clients():
    global fs_mode, auto_update_enabled, previous_fs_mode

    print("\n##############################################")
    print("#       Preparing for Server Clients         #")
    print("##############################################\n")

    print("This mode configures Flex Script for server hosting, ensuring")
    print("all clients (your friends) have consistent mod settings.")
    print("\nIn SERVER mode, Flex Script enables auto-updates and")
    print("prepares a configuration file for easy distribution.")
    print("After completing this process, share the Flex Script and")
    print("fs_settings.json with your server clients for a harmonized multiplayer experience.\n\n\n")


    # Confirmation to proceed
    proceed = proceed_confirmation(history=None)
    if proceed == "cancel":
        print_sep("Process cancelled. Returning to the previous menu.", 2)
        return
    separator_timer(3)

    # Set fs_mode to SERVER and enable auto-update
    original_fs_mode = fs_mode
    if fs_mode != "SERVER":
        previous_fs_mode = fs_mode   # "Deactivate SERVER Mode" goes back to this mode
    fs_mode = "SERVER"
    auto_update_enabled = True

    print_sep("Flex Script is being prepared for server client use.", 2)
    print_sep("FS Mode has been set to SERVER and auto-update is enabled.", 2)

    # Assuming save_settings() function saves the current state to fs_settings.json
    try:
        save_settings()
        print_sep("Current settings saved. Flex Script is ready for server client use.", 3)
        print_sep("You can now send a copy of this FS and Settings to your friends!", 3)
    except Exception as e:
        print(f"ERROR saving settings: {e}")
        separator_timer(2)
        fs_mode = original_fs_mode  # Revert fs_mode on error
        return

    # Prompt to keep in SERVER mode or revert to NORMAL
    choice = input("Press Enter to continue in SERVER mode or type 'normal' to revert to NORMAL mode. \n\nCommand: ").lower().strip()
    if choice == "normal":
        fs_mode = "NORMAL"
        print("Flex Script mode reverted to NORMAL.")
        separator_timer(2)
        save_settings()  # Save the settings again after reverting mode
    else:
        print("Continuing in SERVER mode.")
    separator_timer(2)
        

    # Return to main menu or perform other actions as needed
    


def reset_settings_to_default():
    """
    Resets all the settings files to global default.
    """
    
    global game_directory, steam_mods_directory, mod_directory, defines_van_file_path, species_van_file_path
    global defines_mod_file_path, species_mod_file_path, ethos_max_points, civic_points_base, machine_trait_points
    global machine_max_traits, species_trait_points, species_max_traits, fs_mode
    global defines_mod_name, species_mod_arc_name, symbiosis_directory

    # Resetting all relevant variables to their initial default values
    game_directory = None
    steam_mods_directory = None
    mod_directory = None
    defines_van_file_path = None
    species_van_file_path = None
    defines_mod_file_path = None
    species_mod_file_path = None
    defines_mod_name = None
    species_mod_arc_name = None
    symbiosis_directory = None
    ethos_max_points = None
    civic_points_base = None
    machine_trait_points = None
    machine_max_traits = None
    species_trait_points = None
    species_max_traits = None
    # fs_mode = previous_fs_mode  # or any other default mode you prefer

    # Saving the reset settings
    save_settings()
    print("Settings have been reset to default.")
    separator_timer(2)
    
    
def update_defines_name():
    global defines_name
    defines_name = input("Enter the new name for the Defines file\nincluding the filetype suffix (e.g., '00_defines.txt').\n\nNew name: ").strip()
    separator_timer(2)
    print(f"Defines file name updated to {defines_name}.")
    separator_timer(2)
    save_settings()
    

def update_species_arc_name():
    global species_arc_name
    species_arc_name = input("Enter the new name for the Species Archetypes file\nincluding the filetype suffix (e.g., '00_species_archetypes.txt').\n\n New name: ").strip()
    separator_timer(2)
    print(f"Species Archetypes file name updated to {species_arc_name}.")
    separator_timer(2)
    save_settings()
    

def update_st_confirmation_key():
    global st_confirmation_key
    st_confirmation_key = input("Enter the new Stellaris confirmation key (e.g., 'stellaris.exe'): ").strip()
    separator_timer(2)
    print(f"Stellaris confirmation key updated to {st_confirmation_key}.")
    separator_timer(2)
    save_settings()
    
    
    
####################################################################################






### UPDATE AWARENESS: GAME VERSION, WORKSHOP & STELLAR SYMBIOSIS  ##################


def mpp_descriptor_paths():
    """MPP's own descriptor.mod plus the launcher's copy in Documents/.../mod/ugc_<id>.mod (if present)."""
    paths = []
    if mod_directory:
        paths.append(os.path.join(mod_directory, "descriptor.mod"))
    user_dir = stellaris_user_directory(game_directory)
    if user_dir:
        paths.append(os.path.join(user_dir, "mod", f"ugc_{mod_id}.mod"))
    return [path for path in paths if os.path.isfile(path)]


def game_update_state():
    """Compare the installed Stellaris version with the last run and with MPP's supported_version."""
    game_version = read_game_version(game_directory)
    descriptor_path = os.path.join(mod_directory, "descriptor.mod") if mod_directory else None
    supported = read_descriptor(descriptor_path).get("supported_version") if descriptor_path else None
    changed = bool(game_version and last_seen_stellaris_v and version_key(last_seen_stellaris_v) != version_key(game_version))
    outdated = bool(game_version and supported and not supported_version_matches(supported, game_version))
    return {
        "game_version": game_version,
        "previous": last_seen_stellaris_v,
        "supported": supported,
        "changed": changed,
        "outdated": outdated,
    }


def describe_game_update_state(state):
    lines = [f"Stellaris version: {state['game_version'] or 'unknown (launcher-settings.json not readable)'}"
             f"  (last run: {state['previous'] or 'not recorded yet'})",
             f"MPP supported_version: {state['supported'] or 'unknown'}"]
    if state["changed"]:
        lines.append(f"-> Stellaris was updated from {state['previous']} to {state['game_version']}.")
    if state["outdated"]:
        lines.append(f"-> MPP's descriptor does not cover {state['game_version']} yet.")
    return lines


def editable_symbiosis_descriptors():
    """Descriptors of the Stellar Symbiosis copies that are edited locally (Workshop downloads are skipped)."""
    paths = []
    for mod in symbiosis_mods:
        if mod.get("source") != "workshop":
            paths += mod.get("descriptors", [])
    return unique_paths(paths)


def apply_game_update(game_version, interactive=True):
    """
    Re-sync MPP with the new vanilla files and bump supported_version in MPP's (and Stellar Symbiosis')
    descriptors. Returns True on success.
    """
    if interactive:
        synced = update_mod_files(confirm=False)
    else:
        synced = False
        try:
            changed, notes = sync_mpp_files(
                defines_van_file_path, species_van_file_path,
                defines_mod_file_path, species_mod_file_path,
                current_define_values(), current_species_values(),
            )
            for note in notes:
                print(f" - {note}")
            print("MPP files re-synced with vanilla:" if changed else "MPP files were already in sync with vanilla.")
            for path in changed:
                print(f"   {path}")
            synced = True
        except Exception as error:
            print(f"ERROR while re-syncing MPP: {error}")
    if not synced:
        return False

    for label, paths in (("MPP", mpp_descriptor_paths()), (symbiosis_display_name(), editable_symbiosis_descriptors())):
        try:
            for path, old_value, new_value in bump_descriptors(paths, game_version):
                print(f"{label}: supported_version {old_value or '(none)'} -> {new_value} in {path}")
        except OSError as error:
            print(f"{label}: could not update supported_version: {error}")
    return True


def check_game_update(interactive=True, force=False):
    """
    Detect a Stellaris version change (launcher-settings.json -> rawVersion) and, when enabled, re-sync MPP
    automatically. Returns True if MPP was re-synced.
    """
    global last_seen_stellaris_v
    state = game_update_state()
    for line in describe_game_update_state(state):
        print(line)
    if not state["game_version"]:
        return False

    needs_update = force or state["changed"] or state["outdated"]
    if not needs_update:
        last_seen_stellaris_v = state["game_version"]
        return False
    if interactive and not auto_update_on_game_change and not force:
        # The SETTINGS toggle only applies to the interactive start; --auto is an explicit request
        print("Automatic re-sync on game updates is disabled (SETTINGS). Run UPDATE (6) to re-sync MPP manually.")
        return False
    if not all([defines_van_file_path, species_van_file_path, defines_mod_file_path, species_mod_file_path]):
        print("MPP can't be re-synced automatically: the vanilla or MPP file paths are not known yet.")
        return False

    print(f"### Re-syncing MPP with Stellaris {state['game_version']} ###")
    if apply_game_update(state["game_version"], interactive=interactive):
        last_seen_stellaris_v = state["game_version"]
        return True
    return False


def check_mpp_workshop_update(online=None):
    """Tell the user when Steam has a newer MPP than the local copy. Returns the status dict."""
    global mpp_local_timeupdated
    online = check_workshop_updates if online is None else online
    status = workshop_item_status(mod_id, mod_directory, stellaris_id, online=online)
    for line in describe_workshop_status("MPP (Steam Workshop)", status, online):
        print(line)
    if status["local"] and mpp_local_timeupdated and status["local"] != mpp_local_timeupdated:
        print("   Steam downloaded a new MPP version since the last run. If you use your own values,")
        print("   run UPDATE (6) so Flex Script applies them again.")
    if status["local"]:
        mpp_local_timeupdated = status["local"]
    return status


def detect_symbiosis(report=True, online=None):
    """Find the companion mod (ex "Stellar Symbiosis"), check its supported_version, Workshop state and conflicts with MPP."""
    global symbiosis_mods
    online = check_workshop_updates if online is None else online
    user_dir = stellaris_user_directory(game_directory)
    mods = discover_mods(user_dir, workshop_content_dirs(stellaris_id))
    found = find_symbiosis_mods(mods)
    if symbiosis_directory and os.path.isfile(os.path.join(symbiosis_directory, "descriptor.mod")):
        manual_info = read_descriptor(os.path.join(symbiosis_directory, "descriptor.mod"))
        manual = dict(manual_info, path=symbiosis_directory, source="manual",
                      descriptors=[os.path.join(symbiosis_directory, "descriptor.mod")])
        found = [manual] + [mod for mod in found if not same_path(mod["path"], symbiosis_directory)]
    symbiosis_mods = found
    if not report:
        return found

    if not found:
        print(f"{symbiosis_name} (ex \"Stellar Symbiosis\"): not installed.")
        return found

    game_version = read_game_version(game_directory)
    for mod in found:
        name = mod.get("name") or symbiosis_name
        print(f"{name} detected ({mod.get('source')}): {mod['path']}")
        supported = mod.get("supported_version")
        line = f"   version {mod.get('version') or '?'}, supported_version {supported or '?'}"
        if game_version and supported:
            if supported_version_matches(supported, game_version):
                line += f" - OK for Stellaris {game_version}"
            else:
                line += f" - does NOT cover Stellaris {game_version}"
        print(line)
        if mod.get("remote_file_id"):
            label = f"   {name} (Workshop {mod['remote_file_id']})"
            if mod.get("source") == "workshop":
                status = workshop_item_status(mod["remote_file_id"], mod["path"], stellaris_id, online=online)
                for status_line in describe_workshop_status(label, status, online):
                    print(status_line)
            elif online:
                details = fetch_workshop_details([mod["remote_file_id"]]).get(str(mod["remote_file_id"]))
                if details:
                    print(f"{label}: last published {format_timestamp(details.get('time_updated'))}.")
        else:
            print("   Not on the Steam Workshop yet (no remote_file_id), so only the local copy is checked.")
        conflicts = scan_mod_conflicts(mod["path"], mod_directory)
        if conflicts:
            print("   Conflicts with MPP:")
            for conflict in conflicts:
                print(f"    - {conflict}")
            print("   Load order: for defines the mod loaded LAST wins. Put MPP below (after)"
                  f" {name} in the launcher playset if MPP's picks & points should apply.")
        else:
            print("   No conflicts with MPP (it does not override MPP's defines or species archetypes),"
                  " so their load order does not matter.")
    hint = symbiosis_civic_hint(civic_points_base)
    if hint:
        print(f"   {hint}")
    return found


def run_update_checks(interactive=True, force=False, online=None):
    """Everything Flex Script checks on start: game version, MPP on the Workshop, Stellar Symbiosis."""
    print("\n-- Stellaris version --")
    synced = check_game_update(interactive=interactive, force=force)
    print("\n-- MPP on the Steam Workshop --")
    check_mpp_workshop_update(online=online)
    print("\n-- Companion mods --")
    detect_symbiosis(report=True, online=online)
    return synced


def resolve_paths_quietly():
    """
    Non-interactive version of the path detection, for --auto/--check (never asks anything).
    Returns a list of problems (empty = everything was found).
    """
    global game_directory, steam_mods_directory, mod_directory
    global defines_van_folder_path, species_van_folder_path, defines_van_file_path, species_van_file_path
    global defines_mod_folder_path, species_mod_folder_path, defines_mod_file_path, species_mod_file_path
    global defines_mod_name, species_mod_arc_name
    problems = []

    if not (game_directory and os.path.isfile(os.path.join(game_directory, st_confirmation_key))):
        game_directory = find_stellaris_in_steam_libraries()
        if not game_directory:
            game_directory = next((path for path in generate_game_paths()
                                   if os.path.isfile(os.path.join(path, st_confirmation_key))), None)
    if not game_directory:
        problems.append("Stellaris installation not found.")

    found_mpp = resolve_mpp_directory(mod_directory) or resolve_mpp_directory(steam_mods_directory) or find_mpp_in_steam_libraries()
    if found_mpp:
        mod_directory = found_mpp
        steam_mods_directory = os.path.dirname(found_mpp)
    else:
        problems.append(f"MPP mod folder (Workshop id {mod_id}) not found.")

    if game_directory:
        for sub_folder, file_name, kind in (("defines", defines_name, "defines"), ("species_archetypes", species_arc_name, "species")):
            folder = os.path.join(game_directory, "common", sub_folder)
            if not os.path.isfile(os.path.join(folder, file_name)):
                problems.append(f"Vanilla {file_name} not found in {folder}.")
                continue
            if kind == "defines":
                defines_van_folder_path, defines_van_file_path = folder, os.path.join(folder, file_name)
            else:
                species_van_folder_path, species_van_file_path = folder, os.path.join(folder, file_name)

    if found_mpp:
        for candidates, kind in (
            (build_file_candidates("mpp_defines.txt", defines_mod_name, defines_name, "00_defines.txt"), "defines"),
            (build_file_candidates("mpp_species_archetypes.txt", species_mod_arc_name, species_arc_name, "00_species_archetypes.txt"), "species"),
        ):
            match = None
            for file_name in candidates:
                for dirpath, _, filenames in os.walk(found_mpp):
                    if file_name in filenames:
                        match = (file_name, dirpath)
                        break
                if match:
                    break
            if not match:
                problems.append(f"MPP {kind} file not found in {found_mpp}.")
            elif kind == "defines":
                defines_mod_name, defines_mod_folder_path = match
                defines_mod_file_path = os.path.join(match[1], match[0])
            else:
                species_mod_arc_name, species_mod_folder_path = match
                species_mod_file_path = os.path.join(match[1], match[0])
    return problems


def run_headless(apply_changes, force=False, online=True):
    """
    flexScript --check : report game / MPP / Stellar Symbiosis status, change nothing.
    flexScript --auto  : same, then re-sync MPP and bump supported_version if Stellaris changed
                         (or always with --force), and save fs_settings.json. Never asks anything.
    Returns the process exit code (0 = fine, 1 = something needs attention).
    """
    print(f"Flex Script v{flex_ab_v} - {'AUTO' if apply_changes else 'CHECK'} mode "
          f"({time.strftime('%Y-%m-%d %H:%M')})")
    had_settings = load_settings(verbose=False)
    if not had_settings:
        print("No fs_settings.json next to Flex Script: using automatic detection and MPP's current values.")
    online = online and check_workshop_updates

    problems = resolve_paths_quietly()
    print(f"Stellaris folder: {game_directory or '-'}")
    print(f"MPP folder:       {mod_directory or '-'}")
    for problem in problems:
        print(f"PROBLEM: {problem}")

    if not apply_changes:
        state = game_update_state()
        print("\n-- Stellaris version --")
        for line in describe_game_update_state(state):
            print(line)
        if state["changed"] or state["outdated"]:
            print("-> Run 'flexScript --auto' (or open Flex Script) to re-sync MPP.")
        print("\n-- MPP on the Steam Workshop --")
        check_mpp_workshop_update(online=online)
        print("\n-- Companion mods --")
        detect_symbiosis(report=True, online=online)
        return 1 if problems else 0

    if problems:
        print("\nNothing was changed: fix the problems above (open Flex Script normally to set the paths).")
        return 1

    run_update_checks(interactive=False, force=force, online=online)
    try:
        save_settings(verbose=False)
        print(f"\nSettings saved to {settings_file_path()}")
    except OSError as error:
        print(f"\nERROR saving settings: {error}")
        return 1
    return 0


####################################################################################





### MENU METHODS  ##################################################################


@with_history
def main_menu(history):
    
    while True:    
        separator_timer(0)
        global fs_mode, previous_fs_mode, mod_update_ready

        # Display a different header based on the current mode
        if fs_mode == "SERVER":
            display_server_mode_header()
        else:
            display_main_menu_header()
    
        # SERVER mode specific menu
        if fs_mode == "SERVER":
            
            choice = input("\nEnter your choice (1-3): ").strip().lower()
            separator_timer(1)
            if choice in ["1", "remove", "deactivate"]:
                # Revert to the previous mode
                fs_mode = previous_fs_mode if previous_fs_mode and previous_fs_mode != "SERVER" else "NORMAL"
                previous_fs_mode = fs_mode
                print("SERVER Mode removed. Flex Script mode reverted to:", fs_mode)
                save_settings()  # Save the current state
                continue  # Show the (normal) main menu again

            elif choice == "2" or choice in p_reset:
                prompt = proceed_confirmation(history)
                if prompt in p_yes or prompt in p_continue:
                    main_updated()

            elif choice == "3" or choice in p_quit:
                shutdown("quit")  # Quit Flex Script

            else:
                print("Invalid choice, please try again.")
                continue

        else:

            prompt_text = "Enter your choice (1-12): "
            choice = input(prompt_text).strip().lower()
            separator_timer(1)
            if choice == "1" or choice in p_reset:
                print ("### WARNING!\n\nYou have chosen to reset the settings file.\nThis will reset paths and customization values on that file and restart the whole process...\n")
                answer = proceed_confirmation(history)
                if answer in p_yes or answer in p_continue and not (answer in p_cancel or answer in p_no):
                    reset_settings_to_default()  # Reset the settings to default
                    main_updated()  # Restart the whole process
                    continue
            elif choice in ["2", "customize", "custom"]:
                main_customization()  # Customization menu
            elif choice in ["3", "print_header", "p_header", "print header"]:
                print(header)  # Initial software header
                proceed_confirmation(history=history)
            elif choice == "4" or choice in print_tut:
                # help_prompt("print_tut", history=history)
                print(tutorial)
                separator_timer(2)
                proceed_confirmation(history)
            elif choice == "5" or choice in p_settings:
                settings_menu()  # Settings menu (to be implemented)
            elif choice == "6" or choice == "update":
                update_mod_files()  # Update mod files (to be implemented)
            elif choice == "7" or choice in ["prepare", "server", "client"]:
                prepare_for_server_clients()  # Prepare for server clients (to be implemented)
            elif choice == "8" or choice in p_quit:
                shutdown("quit")  # Quit Flex Script (to be implemented)
            elif choice in ["9", "save"]:
                save_settings()  # Save settings
            elif choice in ["10", "load"]:
                load_settings()  # Load settings
            elif mod_update_ready and (choice == "11" or choice in ["publish", "upload", "steam"]):
                upload_mod_to_steam()
            elif choice in ["12", "check", "status"]:
                run_update_checks(interactive=True)
                save_settings(verbose=False)  # Remember the versions that were just checked
                proceed_confirmation(history)
            elif choice in ["11", "publish", "upload", "steam"]:
                print("PUBLISH becomes available after UPDATE (6) has re-synced the mod files.")
                separator_timer(2)
            else:
                print("Invalid choice, please try again.")
                separator_timer(2)

        separator_timer(1)
    
    
    
@with_history
def main_customization(history=None):
    while True:
        separator_timer(0)
        display_customization_header()  # Display the header
        custom_sleep(4)
        display_values_table()  # Display the value tables
    
        # Ask user for settings preference
        setting = input("\nChoose MPP settings (vanilla, standard, beast, custom) or reset the whole process. \n\nAnswer:  ").lower().strip()
        separator_timer(1)
        # setting = prompt_handler(prompt, history)
        while setting not in ['vanilla', 'standard', 'custom', 'beast', 'reset', 'cancel', 'return']:
            separator_timer(0)
            print("\nInvalid choice. Please choose again.")
            setting = input("\nChoose settings (vanilla, standard, beast, custom): ").lower()
            separator_timer(1)
    
        # Apply settings
        if setting == 'vanilla':
            modify_mod_files_with_defaults("vanilla")
            return True
        elif setting == 'standard':
            modify_mod_files_with_defaults("standard")
            return True
        elif setting == 'beast':
            modify_mod_files_with_defaults("beast")
            return True
        elif setting == 'custom':
            modify_mod_files_custom()
            return True
        elif setting == "return":
            if is_any_custom_none:
                print("This is not possible to do since there are MPP Customizable variables that have null or zero values...\n\nPlease choose a preset of customize it at your taste.")
                continue
            return
        else:
            main_menu()   
    separator_timer(1)
    
    
    
    
def settings_menu():
    global fs_mode, auto_update_on_game_change, check_workshop_updates
    while True:
        print("\n##############################################")
        print("#            Flex Script Settings            #")
        print("##############################################\n")
        print("Choose an option to modify Flex Script settings:\n")
        print("1. Change Flex Script Mode (NORMAL, FAST, RUSH, DEBUG, SERVER)")
        print("    -> Or directly enter a mode (e.g., 'NORMAL', 'DEBUG')")
        print("2. Update Stellaris Game ID")
        print("3. Update Mod ID")
        print("4. Toggle Auto-Update Feature")
        print("5. Update Defines File Name")
        print("6. Update Species Archetypes File Name")
        print("7. Update Stellaris Confirmation Key")
        print("8. Return to Main Menu\n")
        print("-- Updates & companion mods --")
        print(f"9.  Toggle automatic MPP re-sync when Stellaris is updated (now: {'on' if auto_update_on_game_change else 'off'})")
        print(f"10. Toggle the Steam Workshop update check for MPP        (now: {'on' if check_workshop_updates else 'off'})")
        print(f"11. Set the companion mod folder manually                 (now: {symbiosis_directory or 'automatic'})")
        print(f"    ({symbiosis_name}, ex Stellar Symbiosis)\n")

        valid_modes = list(valid_fs_modes)
        choice = input("\n\nEnter your choice (1-11) or a mode: ").strip().upper()

        if choice in valid_modes:
            fs_mode = choice
            separator_timer(1)
            print(f"Flex Script mode changed to {fs_mode}.")
            separator_timer(2)
            save_settings()  # Save the new mode setting
        elif choice == "1":
            change_fs_mode()  # Change Flex Script Mode
        elif choice == "2":
            update_stellaris_id()  # Update Stellaris Game ID
        elif choice == "3":
            update_mod_id()  # Update Mod ID
        elif choice == "4":
            toggle_auto_update()  # Toggle Auto-Update
        elif choice == "5":
            update_defines_name()  # Update Defines File Name
        elif choice == "6":
            update_species_arc_name()  # Update Species Archetypes File Name
        elif choice == "7":
            update_st_confirmation_key()  # Update Stellaris Confirmation Key
        elif choice == "8":
            return  # Return to Main Menu
        elif choice == "9":
            auto_update_on_game_change = toggle_setting("Automatic MPP re-sync on Stellaris updates", auto_update_on_game_change)
            save_settings()
        elif choice == "10":
            check_workshop_updates = toggle_setting("Steam Workshop update check", check_workshop_updates)
            save_settings()
        elif choice == "11":
            update_symbiosis_directory()
        else:
            print("Invalid choice, please try again.")
            separator_timer(1)


####################################################################################







### MAIN METHODS  ##################################################################


def main_updated():
    global game_directory
    global steam_mods_directory
    global mod_directory
    global is_any_custom_none
    global virgin
    global fs_mode
    global any_settings_alteration
    global auto_update_enabled
    register_problems = False
    any_settings_alteration = False
    
    
    # audio_process("play", 0.5)
    
    ## PRINT THE BIG HEADER
    print(header)
    separator_btimer(3,1)
    
    
    ## WARNING 
    print("Ensure you've downloaded the mod first before messing with this software! \n\nDownload link: [https://steamcommunity.com/sharedfiles/filedetails/?id=3038118849]")
    separator_timer(2)
    
    



    ## ATTEMPT TO LOAD FS_SETTINGS.JS
    is_settings_present()
    if fs_settings_present:
        load_settings()
        virgin = False
        print_sep("fl_settings.jason has been successfully loaded....",1)
        print(f"Loaded FS Mode: {fs_mode}...")
        separator_timer(1)
        
    else:
        print("Because it's the first time you're running this FS \nand/or because the fs_settings.jason file isn't in the same directory as flexScript...")
        print("\nFS has to start the PATH DETECTION PROCESS...")
        any_settings_alteration = True
        separator_timer(3)
        
        
    ## IS IT THE FIRST TIME? 
    ## YES? THEN TUTORIAL!
    first_time_run_prompt()  ## Is this the first time this software is running on your computer?
        
    
    ## STELLARIS DIRECTORY FINDING PROCESS
    separator_timer(0)
    print("### PART ONE")
    
    check_path = None
    if game_directory: check_path = path_checker("Stellaris Installation", game_directory, st_confirmation_key)
    # if there is an error on the checked path or if it as no data... Starts the process...
    if check_path is None or game_directory is None:    
        
        any_settings_alteration = True
        print("\n### ATTEMPTING TO AUTOMATICALLY DETECT YOUR STELLARIS INSTALLATION FOLDER ###")   
        separator_timer(2)
     
        game_directory = find_game_folder()
        if game_directory:
            assigning_path_suc_message(game_directory)   
        else:
            assigning_path_unc_message("Stellaris Installation")
            register_problems = True
    else:
        separator_timer(2)
    
    
    ## MPP MOD DIRECTORY FINDING PROCESS
    separator_timer(0)
    print("### PART TWO")
    part_two_error = False
    # The saved path may be the MPP folder or (older FS versions) the Workshop "content/281990" folder above it
    loaded_mpp = resolve_mpp_directory(mod_directory) or resolve_mpp_directory(steam_mods_directory)
    if loaded_mpp:
        if not same_path(loaded_mpp, mod_directory):
            any_settings_alteration = True
        mod_directory = loaded_mpp
        steam_mods_directory = os.path.dirname(loaded_mpp)
        print(f"MPP Mod folder loaded: \"{mod_directory}\"")
    else:
        part_two_error = True
        print_sep("There was a error loading the Steam mods or MPP mod directory path...\n\nWe need to start the MPP Mod folder finding process...", 2)
    # if there is an error on the checked path or if it as no data... Starts the process...
    if part_two_error:

        any_settings_alteration = True
        part_two_error = False
        print("\n### ATTEMPTING TO AUTOMATICALLY DETECT YOUR STELLARIS MPP MOD FOLDER ###")
        separator_timer(2)
        mod_directory = find_mod_folder()
        resolved_mpp = resolve_mpp_directory(mod_directory)
        if resolved_mpp:
            mod_directory = resolved_mpp
            steam_mods_directory = os.path.dirname(resolved_mpp)
        elif mod_directory:
            print(f"Warning: \"{mod_directory}\" does not look like the MPP mod folder (no descriptor.mod with id {mod_id}).")
        if mod_directory:
            assigning_path_suc_message(mod_directory)
            if fs_mode == "DEBUG": print(f"DEBUG_PARTTWO_0: steam_mods_directory:{mod_directory} // steam_mods_directory:{steam_mods_directory}")
        else:
            assigning_path_unc_message("Stellaris Mod Path")
            register_problems = True
    else:
        separator_timer(2)
    
        
    ## STELLARIS FILES FINDING PROCESS
    separator_timer(0)   
    print("### PART THREE")
    print("\n### ATTEMPTING TO AUTOMATICALLY DETECT STELLARIS \"VANILLA\" FILES ###")   
    separator_timer(1)
    defines_van_folder_path, species_van_folder_path = find_game_files(game_directory)
    if defines_van_folder_path and species_van_folder_path:
        subject_message = defines_van_folder_path + " and " + species_van_folder_path
        assigning_path_suc_message(subject_message) 
        if fs_mode == "DEBUG": print(f"DEBUG_PARTTWO_0: defines_van_folder_path:{defines_van_folder_path} // species_van_folder_path:{species_van_folder_path}")
        define_van_files_path()
    else:
        assigning_path_unc_message("Stellaris Vanilla Files Path")
        register_problems = True
        
        
    ## MPP FILES FINDING PROCESS
    separator_timer(0)   
    print("### PART FOUR")
    print("\n### ATTEMPTING TO AUTOMATICALLY DETECT MPP FILES ###")   
    separator_timer(1)
    defines_mod_folder_path, species_mod_folder_path = find_mod_files(mod_directory)
    if defines_mod_folder_path and species_mod_folder_path:
        subject_message = defines_mod_folder_path + " and " + species_mod_folder_path
        assigning_path_suc_message(subject_message)
        if fs_mode == "DEBUG": print(f"DEBUG_PARTTWO_0: defines_mod_folder_path:{defines_mod_folder_path} // species_mod_folder_path:{species_mod_folder_path}")
        define_mod_files_path()   # Refresh the full file paths (the saved ones may point to old MPP file names)
    else:
        assigning_path_unc_message("Stellaris Mod MPP Files Path")
        register_problems = True
 
        
    ## MPP MOD CUSTOMIZATION PROCESS
    separator_timer(0)
    print("### PART FIVE")
    print_sep("\n### ATTEMPTING TO AUTOMATICALLY ASSIGN MPP CUSTOMIZATION VALUES ###",2)   
    check_if_any_custom_is_none()
    customization_succeeded = False
    if is_any_custom_none == True:
        any_settings_alteration = True
        customization_succeeded = False
        if not virgin and fs_settings_present: separator_timer(1), print("At least one of the customization variable is null or zero in fs_settings..."), separator_timer(2) 
        print("\n### INITIATING MPP CUSTOMIZATION PROCESS ###")
        separator_timer(2)
        try:
            detect_symbiosis(report=False)   # So the customization menu can show the companion mod's civic tip
        except Exception:
            pass
        customization_succeeded = main_customization()
        if customization_succeeded:
            print("# Values submitted")
            separator_timer(1)
            print("### CUSTOMIZATION PROCESS's DONE!")
            separator_timer(2)
    
            if fs_mode == "DEBUG": print(f"DEBUG_PARTTWO_0: mod_directory:{mod_directory} // steam_mods_directory:{steam_mods_directory}")
            is_any_custom_none = False
        else:
            print("Something went wrong while assigning the variables...")
            separator_timer(2)
            print("Don't worry...")
            separator_timer(1)
            print("You can set them now, and change them later on FS Menu or set on the jason settings file...")
            separator_timer(3)
            print("Thinking...")
            separator_timer(1)
            register_problems = True

    else:
        customization_succeeded = True
        print_sep("Customization values loaded successfully!", 1)

        
    separator_timer(1)


    ## GAME UPDATE, WORKSHOP & COMPANION MOD CHECKS
    separator_timer(0)
    print("### PART SIX")
    print_sep("\n### CHECKING FOR STELLARIS AND MPP UPDATES ###", 1)
    game_sync_done = False
    previous_checks = (last_seen_stellaris_v, mpp_local_timeupdated)
    try:
        game_sync_done = run_update_checks(interactive=True)
    except Exception as e:
        print(f"### ERROR while checking for updates: {e}")
        register_problems = True
    if (last_seen_stellaris_v, mpp_local_timeupdated) != previous_checks:
        any_settings_alteration = True
    separator_timer(3)


    ## ATTEMPT AUTO-UPDATE  (skipped when the game update check above already re-synced MPP)
    if auto_update_enabled and not game_sync_done:
        print_sep("### ATTEMPTING TO AUTO-UPDATE MPP...", 1)
        try:
            virgin = False
            if update_mod_files():
                print_sep("MPP files updated successfully!", 2)
            else:
                register_problems = True
        except Exception as e:
            print("### ERROR: UPDATE NOT POSSIBLE")
            print(f"Something went wrong while updating...\n\nError: {e}")
            separator_timer(4)
            register_problems = True
    
    
    
    ## ATTEMPT SAVING
    if register_problems or virgin or customization_succeeded or any_settings_alteration:
        print("### ATTEMPTING TO SAVE SETTINGS FILE...")
        separator_timer(1)
        try:
            virgin = False
            save_settings()
            print_sep("fs_settings.jason has been saved successfully!", 2)
        except Exception as e:
            print("### ERROR: SAVING")
            print(f"Something went wrong while saving...\n\nError: {e}")
            separator_timer(4)
            register_problems = True
        
        
        ## IF NO ERRORS
        if not register_problems:
            print_sep("Congratulations!", 1)
            print_sep("Everything is set!", 1)
            print_sep("Now you can play or checkout the flexScript menu for more features!", 2)
        else:
            print_sep("Something went wrong with this process\n\nYou should check out what happened through the FS Menu, troubleshoot or contact us on the steam mod link...", 4)
    
    print_sep("Calling Flex Script Menu...", 1)
    

def parse_cli_args(argv):
    parser = argparse.ArgumentParser(
        prog="flexScript",
        description="Flex Script for the Stellaris mod MPP. Without options it opens the interactive menus.",
    )
    parser.add_argument("--auto", action="store_true",
                        help="no questions: if Stellaris changed version, re-sync MPP with the new vanilla files, "
                             "bump supported_version and save fs_settings.json, then exit")
    parser.add_argument("--check", action="store_true",
                        help="only report the Stellaris version, MPP's Workshop state and the companion mod "
                             "Autonomus: Corpora Stellarum (ex Stellar Symbiosis); change nothing")
    parser.add_argument("--force", action="store_true", help="with --auto: re-sync MPP even if Stellaris did not change")
    parser.add_argument("--offline", action="store_true", help="skip the Steam Web API (Workshop) request")
    args, _unknown = parser.parse_known_args(argv)
    return args


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")   # Never crash on mod names the console can't print
    cli_args = parse_cli_args(sys.argv[1:])
    if cli_args.auto or cli_args.check:
        sys.exit(run_headless(apply_changes=cli_args.auto and not cli_args.check,
                              force=cli_args.force, online=not cli_args.offline))
    main_updated()  # Start with the updated main process
    while True:
        main_menu()     # Then, proceed to the main menu


####################################################################################
































### AUDIO FUNCTIONS  ###############################################################


# def init_audio(file_name):
#     pygame.mixer.init()  # Initialize the mixer module
#     pygame.mixer.music.load(file_name)  # Load the music file

# def play_audio():
#     pygame.mixer.music.play()  # Play the music

# def pause_audio():
#     pygame.mixer.music.pause()  # Pause the music

# def unpause_audio():
#     pygame.mixer.music.unpause()  # Unpause the music

# def set_volume(volume):
#     pygame.mixer.music.set_volume(volume)  # Set volume, range 0.0 to 1.0

# # Example usage
# def audio_process(function, vol):
#     init_audio("sleepless_city.mp3")  # Replace with your audio file name
    
#     if function == "play":
#         play_audio()
#     elif function == "pause":
#         pause_audio()
#     elif function == "unpause":
#         unpause_audio()
#     else:
#         return
#     set_volume(vol)  # Set volume to 50%

# ## "Sleepless City" by Keys of Moon Music is a great


####################################################################################


