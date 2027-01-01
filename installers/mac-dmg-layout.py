# Writes `mac-dmg-layout.zip`, which holds the `.DS_Store` file with Finder's window layout for the Mac disk image.
# Run it again after moving the icons or resizing the window, but not for new artwork of the same size.
#
# pip install ds_store==1.3.3 mac_alias==2.2.3
# python mac-dmg-layout.py

from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from ds_store import DSStore
from mac_alias import Alias
from mac_alias.alias import ALIAS_EJECTABLE_DISK, ALIAS_KIND_FILE, TargetInfo, VolumeInfo

# These match `mac-dmg-background.svg`. Positions are the centers of the icons.
BACKGROUND_SIZE = (660, 400)
ICON_SIZE = 128
ICONS = {"Graphite.app": (130, 186), "Applications": (530, 186)}

# These match the disk image that Graphite's build makes
VOLUME = "Graphite"
BACKGROUND_FOLDER = ".background"
BACKGROUND_FILE = "background.tiff"

TITLE_BAR_HEIGHT = 28
WINDOW_POSITION = (200, 200)

# Shown only to people whose Finder shows hidden files, so they go below the window's visible part
HIDDEN = {".background": (180, 700), ".DS_Store": (330, 700), ".fseventsd": (480, 700), ".Trashes": (630, 700)}

# Finder finds the background by its path, so the date isn't used and stays fixed to give the same file every time
date = datetime(2027, 1, 1, tzinfo=timezone.utc)
volume = VolumeInfo(VOLUME, date, b"H+", ALIAS_EJECTABLE_DISK, 0, b"\0\0", posix_path=f"/Volumes/{VOLUME}")
background = TargetInfo(
	ALIAS_KIND_FILE,
	BACKGROUND_FILE,
	0,
	0,
	date,
	b"\0\0\0\0",
	b"\0\0\0\0",
	folder_name=BACKGROUND_FOLDER,
	carbon_path=f"{VOLUME}:{BACKGROUND_FOLDER}:\0{BACKGROUND_FILE}",
	posix_path=f"/{BACKGROUND_FOLDER}/{BACKGROUND_FILE}",
)

with TemporaryDirectory() as folder:
	file = Path(folder) / ".DS_Store"

	with DSStore.open(str(file), "w+") as layout:
		layout["."]["vSrn"] = ("long", 1)
		layout["."]["bwsp"] = {
			"ShowStatusBar": False,
			"ShowToolbar": False,
			"ShowTabView": False,
			"ShowPathbar": False,
			"ShowSidebar": False,
			"ContainerShowSidebar": False,
			"PreviewPaneVisibility": False,
			"SidebarWidth": 180,
			"WindowBounds": "{{%d, %d}, {%d, %d}}" % (*WINDOW_POSITION, BACKGROUND_SIZE[0], BACKGROUND_SIZE[1] + TITLE_BAR_HEIGHT),
		}
		layout["."]["icvp"] = {
			"viewOptionsVersion": 1,
			"backgroundType": 2,
			"backgroundColorRed": 1.0,
			"backgroundColorGreen": 1.0,
			"backgroundColorBlue": 1.0,
			"backgroundImageAlias": Alias(volume=volume, target=background).to_bytes(),
			"gridOffsetX": 0.0,
			"gridOffsetY": 0.0,
			"gridSpacing": 100.0,
			"arrangeBy": "none",
			"showIconPreview": False,
			"showItemInfo": False,
			"labelOnBottom": True,
			"textSize": 13.0,
			"iconSize": float(ICON_SIZE),
			"scrollPositionX": 0.0,
			"scrollPositionY": 0.0,
		}
		for name, position in (ICONS | HIDDEN).items():
			layout[name]["Iloc"] = position

	# The fixed date and permissions give the same zip every time
	entry = ZipInfo(".DS_Store", date.timetuple()[:6])
	entry.compress_type = ZIP_DEFLATED
	entry.create_system = 3
	entry.external_attr = 0o644 << 16
	with ZipFile(Path(__file__).with_suffix(".zip"), "w") as output:
		output.writestr(entry, file.read_bytes())
