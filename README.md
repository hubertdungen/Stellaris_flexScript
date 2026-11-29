# Flex Script v2.2.0 for Stellaris MPP

Welcome to the Flex Script for the Stellaris Mod "[More Picks and Points: Traits, Civics, Ethics [FLEX EDITION]](https://steamcommunity.com/sharedfiles/filedetails/?id=3038118849)" (MPP). This major update introduces a range of new features, optimizations, and user experience improvements, making the script more intuitive, versatile, and efficient.


## Features

- **Advanced Path Detection:** Automatically detects game and mod paths (including every Steam library listed in Steam's `libraryfolders.vdf`), with options for semi-autonomous and manual input.
- **Server Mode:** Simplified setup for server hosts, facilitating mod synchronization with clients/friends.
- **Customization Interface:** Streamlined process for adjusting Stellaris MPP game settings.
- **Efficient Settings Management:** Robust system for loading and saving settings, enhancing responsiveness.
- **User-Friendly Interaction:** Improved prompts and instructions for a smoother user experience.
- **Optimized Performance:** Adjusted for faster execution, with modes tailored for different user needs.
- **Auto-Update Feature:** Re-syncs MPP's files with the current Stellaris files and re-applies your values (see [How the auto-update works](#how-the-auto-update-works)).
- **Game Update Awareness:** Notices when Stellaris changes version and re-syncs MPP and its `supported_version` automatically.
- **MPP Update Check:** Tells you when a newer MPP is on the Steam Workshop than the copy on your disk.
- **Companion Mod Awareness:** Detects *Autonomus: Corpora Stellarum* (working title *Stellar Symbiosis*) and checks its version, conflicts and civic points.
- **Headless Mode:** `flexScript --auto` / `--check` for shortcuts or the Windows Task Scheduler.
- **Steam Publishing:** After auto-updating, an admin can upload the mod directly to Steam using `steamcmd`.
- **Stellaris 4.6 Support:** Detects the current MPP Workshop file names and updates the full species archetype structure required by Stellaris 4.x.


## Installation

1. **Download the Script:** Download `flexScript.py` (or `flexScript.exe` if using the executable version) from the [GitHub repository](<https://github.com/hubertdungen/Stellaris_flexScript>).
2. **Python Requirements:** If using the Python script, ensure Python is installed on your system. [Download Python](https://www.python.org/downloads/).


## Customization Usage

- Run `flexScript.py` using Python, or execute `flexScript.exe` if using the standalone version.
- Follow the on-screen prompts to locate your Stellaris installation and mod directories.
- Choose your customization options.
- Run and Play!

`fs_settings.json` is always read from and saved next to `flexScript.exe` / `flexScript.py`, even when Flex Script is started from another folder (a shortcut or a scheduled task).

### How the auto-update works

UPDATE (menu `6`, the *Auto-Update* setting, and the automatic re-sync after a game update) rebuilds MPP's two override files from the current game files:

- **`common/species_archetypes/mpp_species_archetypes.txt`** becomes a copy of the game's `00_species_archetypes.txt`, so its structure always matches the installed Stellaris. MPP's own `@variable` tweaks that differ from vanilla (for example the robot trait points) are kept, and your Flex Script values (machine/species trait points and max traits) are applied.
- **`common/defines/mpp_defines.txt`** stays a *minimal* override with only the keys MPP changes (`ETHOS_MAX_POINTS`, `GOVERNMENT_CIVIC_POINTS_BASE`). Flex Script checks them against the game's defines and follows them if Paradox moves them to another block or renames them (you get a note). Copying the whole 200 KB `00_defines.txt` into MPP, as versions before 2.1.3 did, silently reset every define other mods change.
- If an old MPP copy still names its defines file `00_defines.txt` (same name as the game's, so it replaces it), that file is kept as a full copy.
- A setting that is not set yet (empty in `fs_settings.json`) keeps the value that is already in MPP's file instead of writing `None`.
- The previous files are copied to `fs_backups/<date>-update/` next to Flex Script (never inside the mod folder, so backups are never uploaded). The newest 10 backups are kept.

### Game updates, MPP updates and the companion mod

On every start (PART SIX) and with menu option `12. CHECK`, Flex Script:

1. Reads the installed version from `<Stellaris>/launcher-settings.json` (`rawVersion`, e.g. `v4.6.0`) and compares it with the version seen on the last run (`last_seen_stellaris_v` in `fs_settings.json`) and with MPP's `supported_version`. If Stellaris changed (or MPP's descriptor does not cover it), it re-syncs MPP as described above and sets `supported_version` to `vX.Y.*` in MPP's `descriptor.mod` and in the launcher's `Documents/Paradox Interactive/Stellaris/mod/ugc_3038118849.mod`. Turn this off with SETTINGS → `9`.
2. Compares MPP's `timeupdated` in Steam's `steamapps/workshop/appworkshop_281990.acf` with Steam's public Web API (`ISteamRemoteStorage/GetPublishedFileDetails`, no key needed; only the Workshop id is sent) and tells you when a newer MPP is available. Turn the web request off with SETTINGS → `10` (the local Steam manifest is still checked).
3. Looks for the companion mod **Autonomus: Corpora Stellarum** (working titles *Stellar Symbiosis* / *Corporate Cosmos*) in `Documents/Paradox Interactive/Stellaris/mod` and in the Workshop folders, by its development folder (`stellar_symbiosis_dev/symbiosis`), its `common/scripted_variables/sym_00_config.txt` file or any of its names (the name already changed twice). When found it:
   - lists it with its version and warns if its `supported_version` does not cover the installed game;
   - warns about conflicts with MPP (it setting `ETHOS_MAX_POINTS` / `GOVERNMENT_CIVIC_POINTS_BASE`, redefining species archetypes or trait-point variables, or using MPP's file names) and gives the load-order tip;
   - suggests +1 `GOVERNMENT_CIVIC_POINTS_BASE` in the customization menu, because it adds new civics;
   - after a game update, also bumps its `supported_version` (only that line, and only in local copies, never in a Workshop download), and checks the Workshop once it has a `remote_file_id`.
   If it is somewhere else, set its folder with SETTINGS → `11`.

### Command line (headless) mode

```
flexScript.exe --check            # report only: game version, MPP on the Workshop, companion mod. Changes nothing.
flexScript.exe --auto             # if Stellaris changed: re-sync MPP, bump supported_version, save fs_settings.json
flexScript.exe --auto --force     # re-sync MPP even if Stellaris did not change
flexScript.exe --check --offline  # skip the Steam Web API request
```

`--auto` never asks anything, so it can run from a shortcut or a scheduled task. It uses the paths and values in `fs_settings.json` (or detects the paths and keeps MPP's current values when there is no settings file) and exits with code `0` (fine) or `1` (something needs attention). It always re-syncs after a game update, even if SETTINGS → `9` is off (that toggle is for the interactive start). With Python use `python flexScript.py --auto`.

Flex Script does not create scheduled tasks itself. To run it at every logon, for example:

```
schtasks /Create /TN "Flex Script MPP auto-update" /SC ONLOGON /TR "\"C:\Path\To\flexScript.exe\" --auto"
```

### Publishing to Steam

Flex Script can upload the mod to Steam Workshop after an auto-update. This requires Valve's command line tool [`steamcmd`](https://developer.valvesoftware.com/wiki/SteamCMD).

#### Installing SteamCMD
- **Windows**: double-click the bundled `install_steamcmd.bat`. It downloads `steamcmd.zip`, extracts it into a `steamcmd` folder next to the batch file and runs the initial setup.
- **Linux**: run `install_steamcmd.sh` (requires `curl` and `tar`). SteamCMD will be placed in a `steamcmd` folder alongside the script.

Ensure the SteamCMD directory is on your `PATH` or note its full path for later use.

#### Publishing
1. Set the environment variable `STEAM_USERNAME` for the Steam account that owns the mod, or enter it when prompted.
2. Run Flex Script and let the auto-update complete. Once finished, the menu reveals a `PUBLISH: Upload mod to Steam` option.
3. Select the publish option. Flex Script first checks that the content folder really is the MPP folder (a `descriptor.mod` with `remote_file_id="3038118849"`, never the Workshop `content/281990` folder with all your mods), shows the values in the files about to be uploaded and warns when they are not the *standard* preset, and asks you to confirm.
4. Flex Script then creates a `workshop_build.vdf` with the necessary `appid`, `publishedfileid`, `contentfolder`, preview image, description, and changenote, and runs `steamcmd +login <user> +workshop_build_item workshop_build.vdf +quit` to upload the mod files. SteamCMD will prompt for your password and Steam Guard code directly.

Tip for the MPP author: Flex Script applies *your* customization values when it re-syncs, so set the customization to the *standard* preset before you re-sync a copy you are going to publish.

For more information consult Valve's [Workshop Publishing](https://developer.valvesoftware.com/wiki/Workshop_Publishing) guide.


## Server Mode Usage

The server mode streamlines the setup process for multiplayer sessions, making it easy to share custom settings with friends:

1. **Set Up Your Settings:** First, configure your Flex Script settings (follow the Customization Usage tips above) to your preference in NORMAL mode (or other than SERVER mode).
2. **Prepare Server Mode:** Convert your Flex Script into a server-ready version through the Flex Script Menu (select "SERVER MODE"). This process adjusts the script to work efficiently for multiplayer sessions.
3. **Share with Friends:** Distribute the server-ready Flex Script executable (`flexScript.exe`) and the corresponding settings file (`fs_settings.json`) to your friends.
4. **Easy Client Setup:** Your friends should place both the executable and the settings file anywhere in the same directory on their system.
5. **Run and Play:** Have your friends run the `flexScript.exe`. The script will automatically configure their game using the shared settings, ensuring everyone is synchronized for multiplayer gameplay. 
6. **Have fun!!!**

This mode ensures a quick and hassle-free setup for all players involved in the multiplayer session, providing a smooth and enjoyable gaming experience.


## Contributing

Feedback and contributions are welcome. Please feel free to fork the repository, make your changes, and submit a pull request.

Before sending changes, run the self-check (plain `assert`s, no extra packages). It works only in temporary folders and never touches your game, your mods or the network:

```
python selfcheck.py
```

To rebuild the executable, run `autocompile.bat` or `python -m PyInstaller --noconfirm flexScript.spec` (the exe is written to `dist/`).


## Support and Contact

If you encounter any issues or have questions, please [open an issue](https://github.com/hubertdungen/Stellaris_flexScript/issues/new/choose) on GitHub or contact me through the [Steam MPP mod comment section](https://steamcommunity.com/workshop/filedetails/?id=3038118849).


## Version History

- **v2.2.0:** Game update awareness (re-sync + `supported_version` bump), MPP Workshop update check, companion mod (*Autonomus: Corpora Stellarum*, ex *Stellar Symbiosis*) detection, `--auto` / `--check` headless mode, Steam library detection via `libraryfolders.vdf`, backups before every update, and the defines override now follows the block vanilla uses. Fixes: the saved MPP folder could point at the whole Workshop `content/281990` folder (which also made the publish step upload every subscribed mod), *custom* values were never saved, values could be written as `None`, the update could not be cancelled, Enter cancelled SERVER mode preparation, `fs_settings.json` was saved in the current folder instead of next to Flex Script, and the BEAST preset table did not match the values it applies.
- **v2.1.4:** New mod title without "&" and "|". Stellaris 4.6 silently skipped the mod because of the old title (the checksum stayed vanilla, so no extra points).
- **v2.1.3:** Stellaris 4.6 support. "Update mod files" now writes only the two MPP defines, so it no longer resets defines from other mods (Planetary Diversity bug), and keeps the mechanical trait values.
- **v2.1.2:** Updates the publish workflow, Workshop description/changenote files, and Stellaris 4.4 MPP file detection.
- **v2.1.1:** Adds SteamCMD helper scripts and publish menu support.
- **v2.1.0:** Major overhaul with new features and optimizations.
- Previous versions: See the [changelog](https://github.com/hubertdungen/Stellaris_flexScript/commits/main/) for detailed version history.


## License

This project is licensed under the MIT License.


<p align="center"><a href="https://dlforge.dungenlabs.com"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/branding/dlforge-logo-negative.svg"><img src="docs/branding/dlforge-logo.svg" alt="DL Forge" width="120"></picture></a></p>
