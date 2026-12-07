# Copyright (c) 2022-2026 José Manuel Barroso Galindo <theypsilon@gmail.com>

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

# You can download the latest version of this tool from:
# https://github.com/theypsilon/Update_All_MiSTer
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
from urllib.parse import urlparse

from update_all.constants import CHIPSTER6502_ARTWORK_DEFAULT_STYLE, CHIPSTER6502_ARTWORK_STYLES, \
    CHIPSTER6502_ARTWORK_PACKS


@dataclass
class Database:
    db_id: str
    db_url: str
    title: str

    def with_title(self, title: str):
        return Database(self.db_id, self.db_url, title)


DB_ID_DISTRIBUTION_MISTER = 'distribution_mister'
DEFAULT_ENCC_FORKS = 'pinned_linux'
COIN_OP_COLLECTION_RELEASES: Tuple[str, ...] = ('public', 'beta', 'alpha')
DEFAULT_COIN_OP_COLLECTION_RELEASES = COIN_OP_COLLECTION_RELEASES[0]
_COIN_OP_COLLECTION_EXCLUDE_BETA = '!coinop-collection-beta'
_COIN_OP_COLLECTION_EXCLUDE_ALPHA = '!coinop-collection-alpha'
_COIN_OP_COLLECTION_FILTERS_BY_RELEASES: Dict[str, Optional[str]] = {
    'public': None,  # No filter: the db's own default excludes beta and alpha cores.
    'beta': f'[MiSTer] {_COIN_OP_COLLECTION_EXCLUDE_ALPHA}',
    'alpha': '[MiSTer]',
}


def coin_op_collection_filter_by_releases(releases: str) -> Optional[str]:
    return _COIN_OP_COLLECTION_FILTERS_BY_RELEASES.get(releases, _COIN_OP_COLLECTION_FILTERS_BY_RELEASES[DEFAULT_COIN_OP_COLLECTION_RELEASES])


def coin_op_collection_releases_by_filter(db_filter: Optional[str]) -> str:
    if db_filter is None or db_filter.strip() == '':
        return 'public'
    terms = db_filter.lower().split()
    if _COIN_OP_COLLECTION_EXCLUDE_ALPHA in terms:
        return 'public' if _COIN_OP_COLLECTION_EXCLUDE_BETA in terms else 'beta'
    return 'alpha'
DB_ID_NAMES_TXT = 'names_txt'
DB_ID_ARCADE_NAMES_TXT = 'arcade_names_txt'
DB_ID_MREXT_ALL = 'mrext/all'
DB_ID_MREXT_TAPTO = 'mrext/tapto'
DB_ID_ZAPAROO_MISTER = 'ZaparooProject/Zaparoo_MiSTer'
DB_ID_DEGAUSS = 'degauss'
DB_URL_JTPREMIUM_DEPRECATED = 'https://raw.githubusercontent.com/jotego/jtpremium/main/jtbindb.json.zip'
DB_URL_MISTERSAM_FILES_DEPRECATED = 'https://raw.githubusercontent.com/mrchrisster/MiSTer_SAM/main/MiSTer_SAMdb.json'
DB_ID_COIN_OP_COLLECTION_DEPRECATED = 'atrac17/Coin-Op_Collection'
DB_ID_UBERYOJI_BOOT_ROMS_DEPRECATED = 'uberyoji_mister_boot_roms'

class AllDBs:
    def __init__(self):
        self.UPDATE_ALL_MISTER = Database(db_id='update_all_mister', db_url='https://raw.githubusercontent.com/theypsilon/Update_All_MiSTer/db/update_all_db.json', title='Update All files')

        # Distribution MiSTer
        self.MISTER_PINNED_LINUX_DISTRIBUTION_MISTER = Database(db_id=DB_ID_DISTRIBUTION_MISTER, db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/distribution-mister-pinned-linux/db.json.zip', title='Main Distribution: MiSTer-devel')
        self.MISTER_DEVEL_DISTRIBUTION_MISTER = Database(db_id=DB_ID_DISTRIBUTION_MISTER, db_url='https://raw.githubusercontent.com/MiSTer-devel/Distribution_MiSTer/main/db.json.zip', title='Main Distribution: MiSTer-devel (Edge Linux)')
        self.MISTER_DB9_DISTRIBUTION_MISTER = Database(db_id=DB_ID_DISTRIBUTION_MISTER, db_url='https://raw.githubusercontent.com/MiSTer-DB9/Distribution_MiSTer/main/dbencc.json.zip', title='Main Distribution: DB9 / SNAC8')
        self.MISTER_AITORGOMEZ_DISTRIBUTION_MISTER = Database(db_id=DB_ID_DISTRIBUTION_MISTER, db_url='https://www.aitorgomez.net/static/mistermain/db.json.zip', title='Main Distribution: AitorGomez Fork')

        # JT
        self.JTCORES = Database(db_id='jtcores', db_url='https://raw.githubusercontent.com/jotego/jtcores_mister/main/jtbindb.json.zip', title='JTCORES for MiSTer')

        # NAMES TXT
        self.NAMES_CHAR54_MANUFACTURER_EU_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR54_Manufacturer_EU.json', title='Names TXT: CHAR54 Manufacturer EU')
        self.NAMES_CHAR28_MANUFACTURER_EU_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR28_Manufacturer_EU.json', title='Names TXT: CHAR28 Manufacturer EU')
        self.NAMES_CHAR28_MANUFACTURER_US_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR28_Manufacturer_US.json', title='Names TXT: CHAR28 Manufacturer US')
        self.NAMES_CHAR28_MANUFACTURER_JP_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR28_Manufacturer_JP.json', title='Names TXT: CHAR28 Manufacturer JP')
        self.NAMES_CHAR28_COMMON_EU_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR28_Common_EU.json', title='Names TXT: CHAR28 Common EU')
        self.NAMES_CHAR28_COMMON_US_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR28_Common_US.json', title='Names TXT: CHAR28 Common US')
        self.NAMES_CHAR28_COMMON_JP_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR28_Common_JP.json', title='Names TXT: CHAR28 Common JP')
        self.NAMES_CHAR18_MANUFACTURER_EU_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR18_Manufacturer_EU.json', title='Names TXT: CHAR18 Manufacturer EU')
        self.NAMES_CHAR18_MANUFACTURER_US_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR18_Manufacturer_US.json', title='Names TXT: CHAR18 Manufacturer US')
        self.NAMES_CHAR18_MANUFACTURER_JP_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR18_Manufacturer_JP.json', title='Names TXT: CHAR18 Manufacturer JP')
        self.NAMES_CHAR18_COMMON_EU_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR18_Common_EU.json', title='Names TXT: CHAR18 Common EU')
        self.NAMES_CHAR18_COMMON_US_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR18_Common_US.json', title='Names TXT: CHAR18 Common US')
        self.NAMES_CHAR18_COMMON_JP_TXT = Database(db_id=DB_ID_NAMES_TXT, db_url='https://raw.githubusercontent.com/ThreepwoodLeBrush/Names_MiSTer/dbs/names_CHAR18_Common_JP.json', title='Names TXT: CHAR18 Common JP')

        # ARCADE NAMES TXT
        self.ARCADE_NAMES_EU_TXT = Database(db_id=DB_ID_ARCADE_NAMES_TXT, db_url='https://raw.githubusercontent.com/PigSaint/ArcadeNames_MiSTer/dbs/arcade_names_EU.json', title='Arcade Names TXT: EU')
        self.ARCADE_NAMES_US_TXT = Database(db_id=DB_ID_ARCADE_NAMES_TXT, db_url='https://raw.githubusercontent.com/PigSaint/ArcadeNames_MiSTer/dbs/arcade_names_US.json', title='Arcade Names TXT: US')
        self.ARCADE_NAMES_JP_TXT = Database(db_id=DB_ID_ARCADE_NAMES_TXT, db_url='https://raw.githubusercontent.com/PigSaint/ArcadeNames_MiSTer/dbs/arcade_names_JP.json', title='Arcade Names TXT: JP')

        # ROMS
        self.BIOS = Database(db_id='bios_db', db_url='https://raw.githubusercontent.com/ajgowans/BiosDB_MiSTer/db/bios_db.json.zip', title='BIOS Database')
        self.ARCADE_ROMS = Database(db_id='arcade_roms_db', db_url='https://raw.githubusercontent.com/zakk4223/ArcadeROMsDB_MiSTer/db/arcade_roms_db.json.zip', title='Arcade ROMs Database')
        self.UBERYOJI_BOOT_ROMS = Database(db_id='uberyoji_mister_boot_roms_mgl', db_url='https://raw.githubusercontent.com/uberyoji/mister-boot-roms/main/db/uberyoji_mister_boot_roms_mgl.json', title='Uberyoji Boot ROMs')

        # UNOFFICIAL CORES
        self.THEYPSILON_UNOFFICIAL_DISTRIBUTION = Database(db_id='theypsilon_unofficial_distribution', db_url='https://raw.githubusercontent.com/theypsilon/Distribution_Unofficial_MiSTer/main/unofficialdb.json.zip', title='theypsilon Unofficial Distribution')
        self.LLAPI_FOLDER = Database(db_id='llapi_folder', db_url='https://raw.githubusercontent.com/MiSTer-LLAPI/LLAPI_folder_MiSTer/main/llapidb.json.zip', title='LLAPI Folder')
        self.ARCADE_OFFSET_FOLDER = Database(db_id='arcade_offset_folder', db_url='https://raw.githubusercontent.com/Toryalai1/Arcade_Offset/db/arcadeoffsetdb.json.zip', title='Arcade Offset folder')
        self.COIN_OP_COLLECTION = Database(db_id='Coin-OpCollection/Distribution-MiSTerFPGA', db_url='https://raw.githubusercontent.com/Coin-OpCollection/Distribution-MiSTerFPGA/db/db.json.zip', title='Coin-Op Collection')
        self.RETROACHIEVEMENTS_DB = Database(db_id='theypsilon/RetroAchievementsDB_MiSTer', db_url='https://raw.githubusercontent.com/theypsilon/RetroAchievementsDB_MiSTer/db/db.json.zip', title='RetroAchievements Cores')
        self.YC_BUILDS = Database(db_id='MikeS11/YC_Builds-MiSTer', db_url='https://raw.githubusercontent.com/MikeS11/YC_Builds-MiSTer/db/db.json.zip', title='Y/C Builds')
        self.ALT_CORES = Database(db_id='ajgowans/alt-cores', db_url='https://raw.githubusercontent.com/ajgowans/alt-cores/db/db.json.zip', title='Alt Cores')
        self.DUAL_RAM_CONSOLE_CORES = Database(db_id='TheJesusFish/Dual-Ram-Console-Cores', db_url='https://raw.githubusercontent.com/TheJesusFish/Dual-Ram-Console-Cores/db/db.json.zip', title='Dual RAM Console Cores (TheJesusFish)')

        # UNOFFICIAL SCRIPTS
        self.MISTER_MONITOR = Database(db_id='chipster6502/MiSTer_monitor_DB', db_url='https://raw.githubusercontent.com/chipster6502/MiSTer_monitor_DB/db/db.json.zip', title='MiSTer Monitor')
        self.TTY2OLED_FILES = Database(db_id='tty2oled_files', db_url='https://raw.githubusercontent.com/venice1200/MiSTer_tty2oled/main/tty2oleddb.json', title='tty2oled files')
        self.I2C2OLED_FILES = Database(db_id='i2c2oled_files', db_url='https://raw.githubusercontent.com/venice1200/MiSTer_i2c2oled/main/i2c2oleddb.json', title='i2c2oled files')
        self.MISTERSAM_FILES = Database(db_id='MiSTer_SAM_files', db_url='https://raw.githubusercontent.com/mrchrisster/MiSTer_SAM/db/db.json.zip', title='MiSTer SAM files')
        self.TEST_SUITES_240P = Database(db_id='ajgowans/240p', db_url='https://raw.githubusercontent.com/ajgowans/240p/db/db.json.zip', title='240p Test Suites')
        self.WIZZO_MREXT_FILES = Database(db_id=DB_ID_MREXT_ALL, db_url='https://raw.githubusercontent.com/wizzomafizzo/mrext/main/releases/all.json', title='MiSTer Extensions (wizzo)')
        self.RETROSPY = Database(db_id='retrospy/retrospy-MiSTer', db_url='https://raw.githubusercontent.com/retrospy/retrospy-MiSTer/db/db.json.zip', title='RetroSpy')
        self.ANIME0T4KU_MISTER_SCRIPTS = Database(db_id='anime0t4ku_mister_scripts', db_url='https://raw.githubusercontent.com/Anime0t4ku/0t4ku-mister-scripts/db/db/scripts.json.zip', title='Anime0t4ku MiSTer Scripts')
        self.ZAPAROO_MISTER = Database(db_id=DB_ID_ZAPAROO_MISTER, db_url='https://raw.githubusercontent.com/ZaparooProject/Zaparoo_MiSTer/db/db.json.zip', title='Zaparoo')
        self.DEGAUSS = Database(db_id=DB_ID_DEGAUSS, db_url='https://github.com/giancarloerra/Degauss/releases/latest/download/degauss.json.zip', title='Degauss')

        # HYBRID CORES
        self.MISTER_FRONTIER = Database(db_id='MiSTerOrganize/MiSTer_Frontier', db_url='https://raw.githubusercontent.com/MiSTerOrganize/MiSTer_Frontier/db/db.json.zip', title='MiSTer Frontier')
        self.NDS4MISTER = Database(db_id='nds4mister', db_url='https://raw.githubusercontent.com/SplashDev88/NDS4MiSTer/downloader/db.json', title='NDS4MiSTer')

        # MULTIDATABASES
        self.CIFS_SCRIPTS = Database(db_id='MultiDatabases/cifs-scripts', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/cifs-scripts/db.json', title='CIFS Scripts')
        self.DISC_TOOLS = Database(db_id='MultiDatabases/disc-tools', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/disc-tools/db.json', title='Disc Tools')
        self.SHMUP_DECK = Database(db_id='MultiDatabases/shmup-deck', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/shmup-deck/db.json', title='Shmup Deck')
        self.DREAMSTER = Database(db_id='MultiDatabases/dreamster', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/dreamster/db.json', title='DreamSTer')
        self.DUKE3D = Database(db_id='MultiDatabases/duke3d', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/duke3d/db.json', title='MiSTer Duke3D')
        self.MALDITA_CASTILLA = Database(db_id='MultiDatabases/maldita-castilla', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/maldita-castilla/db.json', title='Maldita Castilla MiSTer')
        self.MEGAVGMDRIVE = Database(db_id='MultiDatabases/megavgmdrive', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/megavgmdrive/db.json', title='MegaVGMDrive')
        self.MISTERFIN = Database(db_id='MultiDatabases/misterfin', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/misterfin/db.json.zip', title='MiSTerFin')
        self.MISTER_DVD = Database(db_id='MultiDatabases/mister-dvd', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/mister-dvd/db.json', title='MiSTer DVD')
        self.MISTER_HIFI = Database(db_id='MultiDatabases/mister-hifi', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/mister-hifi/db.json', title='MiSTer Hi-Fi')
        self.MISTER_QUAKE = Database(db_id='MultiDatabases/mister-quake', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/mister-quake/db.json', title='MiSTer Quake')
        self.DIABLO = Database(db_id='MultiDatabases/diablo', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/diablo/db.json.zip', title='Diablo MiSTer')
        self.NBLOOD = Database(db_id='MultiDatabases/nblood', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/nblood/db.json', title='NBlood MiSTer')
        self.MMS2_GB = Database(db_id='MultiDatabases/mms2-gb', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/mms2-gb/db.json', title='MMS2 GB Core')
        self.PAPRIUM = Database(db_id='MultiDatabases/paprium', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/paprium/db.json', title='Paprium MegaDrive')
        self.PHYSICAL_DISC = Database(db_id='MultiDatabases/physical-disc', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/physical-disc/db.json', title='Physical CD Support')
        self.SOLARUS = Database(db_id='MultiDatabases/solarus', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/solarus/db.json', title='Solarus MiSTer')
        self.SONIC_MANIA = Database(db_id='MultiDatabases/sonic-mania', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/sonic-mania/db.json', title='Sonic Mania MiSTer')
        self.THREE_S_ARM = Database(db_id='MultiDatabases/3s-arm', db_url='https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/3s-arm/db.json', title='3S-ARM')

        # BORDERS
        self.DINIERTO_GBA_BORDERS = Database(db_id='Dinierto/MiSTer-GBA-Borders', db_url='https://raw.githubusercontent.com/Dinierto/MiSTer-GBA-Borders/db/db.json.zip', title='Dinierto GBA Borders')

        # WALLPAPERS
        self.RANNYSNICE_WALLPAPERS = Database(db_id='Ranny-Snice/Ranny-Snice-Wallpapers', db_url='https://raw.githubusercontent.com/Ranny-Snice/Ranny-Snice-Wallpapers/db/db.json.zip', title='Ranny Snice Wallpapers')
        self.ANIME0T4KU_WALLPAPERS = Database(db_id='anime0t4ku_wallpapers', db_url='https://raw.githubusercontent.com/Anime0t4ku/MiSTerWallpapers/db/db/0t4kuwallpapers.json.zip', title='Anime0t4ku Wallpapers')
        self.PCN_CHALLENGE_WALLPAPERS = Database(db_id='pcn_challenge_wallpapers', db_url='https://raw.githubusercontent.com/Anime0t4ku/MiSTerWallpapers/db/db/pcnchallenge.json.zip', title='PCN Challenge Wallpapers')

        # ARTWORK (box2d databases from MiSTer_artwork_pack/PACK_FORMAT.md)
        self.ARTWORKDB_3DO = Database(db_id='chipster6502/artworkdb-3do', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/3do_box2d.json.zip', title='3DO Artwork')
        self.ARTWORKDB_ATARI5200 = Database(db_id='chipster6502/artworkdb-atari5200', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari5200_box2d.json.zip', title='Atari 5200 Artwork')
        self.ARTWORKDB_ATARI7800 = Database(db_id='chipster6502/artworkdb-atari7800', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari7800_box2d.json.zip', title='Atari 7800 Artwork')
        self.ARTWORKDB_AMIGACD32 = Database(db_id='chipster6502/artworkdb-amigacd32', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/amigacd32_box2d.json.zip', title='Amiga CD32 Artwork')
        self.ARTWORKDB_ARCADE = Database(db_id='chipster6502/artworkdb-arcade', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-arcade/db/arcade_box2d.json.zip', title='Arcade Artwork')
        self.ARTWORKDB_ATARI2600 = Database(db_id='chipster6502/artworkdb-atari2600', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari2600_box2d.json.zip', title='Atari 2600 Artwork')
        self.ARTWORKDB_ATARILYNX = Database(db_id='chipster6502/artworkdb-atarilynx', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atarilynx_box2d.json.zip', title='Atari Lynx Artwork')
        self.ARTWORKDB_CD_I = Database(db_id='chipster6502/artworkdb-cd-i', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/cd-i_box2d.json.zip', title='CD-i Artwork')
        self.ARTWORKDB_COLECO = Database(db_id='chipster6502/artworkdb-coleco', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/coleco_box2d.json.zip', title='Coleco Artwork')
        self.ARTWORKDB_FDS = Database(db_id='chipster6502/artworkdb-fds', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/fds_box2d.json.zip', title='FDS Artwork')
        self.ARTWORKDB_GAMEBOY = Database(db_id='chipster6502/artworkdb-gameboy', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gameboy_box2d.json.zip', title='Game Boy Artwork')
        self.ARTWORKDB_GBA = Database(db_id='chipster6502/artworkdb-gba', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gba_box2d.json.zip', title='GBA Artwork')
        self.ARTWORKDB_GBC = Database(db_id='chipster6502/artworkdb-gbc', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gbc_box2d.json.zip', title='Game Boy Color Artwork')
        self.ARTWORKDB_GAMEGEAR = Database(db_id='chipster6502/artworkdb-gamegear', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/gamegear_box2d.json.zip', title='Game Gear Artwork')
        self.ARTWORKDB_GENESIS = Database(db_id='chipster6502/artworkdb-genesis', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/genesis_box2d.json.zip', title='Genesis Artwork')
        self.ARTWORKDB_INTELLIVISION = Database(db_id='chipster6502/artworkdb-intellivision', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/intellivision_box2d.json.zip', title='Intellivision Artwork')
        self.ARTWORKDB_JAGUAR = Database(db_id='chipster6502/artworkdb-jaguar', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/jaguar_box2d.json.zip', title='Jaguar Artwork')
        self.ARTWORKDB_MEGACD = Database(db_id='chipster6502/artworkdb-megacd', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/megacd_box2d.json.zip', title='Mega CD Artwork')
        self.ARTWORKDB_N64 = Database(db_id='chipster6502/artworkdb-n64', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/n64_box2d.json.zip', title='N64 Artwork')
        self.ARTWORKDB_NEOGEO = Database(db_id='chipster6502/artworkdb-neogeo', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeo_box2d.json.zip', title='Neo Geo Artwork')
        self.ARTWORKDB_NES = Database(db_id='chipster6502/artworkdb-nes', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_box2d.json.zip', title='NES Artwork')
        self.ARTWORKDB_NEOGEO_CD = Database(db_id='chipster6502/artworkdb-neogeo-cd', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeo-cd_box2d.json.zip', title='Neo Geo CD Artwork')
        self.ARTWORKDB_NEOGEOPOCKET = Database(db_id='chipster6502/artworkdb-neogeopocket', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeopocket_box2d.json.zip', title='Neo Geo Pocket Artwork')
        self.ARTWORKDB_NEOGEOPOCKET_COLOR = Database(db_id='chipster6502/artworkdb-neogeopocket-color', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeopocket-color_box2d.json.zip', title='Neo Geo Pocket Color Artwork')
        self.ARTWORKDB_ODYSSEY2 = Database(db_id='chipster6502/artworkdb-odyssey2', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/odyssey2_box2d.json.zip', title='Odyssey 2 Artwork')
        self.ARTWORKDB_PSX = Database(db_id='chipster6502/artworkdb-psx', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sony/db/psx_box2d.json.zip', title='PSX Artwork')
        self.ARTWORKDB_S32X = Database(db_id='chipster6502/artworkdb-s32x', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/s32x_box2d.json.zip', title='Sega 32X Artwork')
        self.ARTWORKDB_SG_1000 = Database(db_id='chipster6502/artworkdb-sg-1000', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/sg-1000_box2d.json.zip', title='SG-1000 Artwork')
        self.ARTWORKDB_SMS = Database(db_id='chipster6502/artworkdb-sms', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/sms_box2d.json.zip', title='SMS Artwork')
        self.ARTWORKDB_SNES = Database(db_id='chipster6502/artworkdb-snes', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/snes_box2d.json.zip', title='SNES Artwork')
        self.ARTWORKDB_SATELLAVIEW = Database(db_id='chipster6502/artworkdb-satellaview', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/satellaview_box2d.json.zip', title='Satellaview Artwork')
        self.ARTWORKDB_SATURN = Database(db_id='chipster6502/artworkdb-saturn', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/saturn_box2d.json.zip', title='Saturn Artwork')
        self.ARTWORKDB_SUPERGRAFX = Database(db_id='chipster6502/artworkdb-supergrafx', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/supergrafx_box2d.json.zip', title='SuperGrafx Artwork')
        self.ARTWORKDB_TGFX16 = Database(db_id='chipster6502/artworkdb-tgfx16', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/tgfx16_box2d.json.zip', title='TurboGrafx-16 Artwork')
        self.ARTWORKDB_TGFX16_CD = Database(db_id='chipster6502/artworkdb-tgfx16-cd', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/tgfx16-cd_box2d.json.zip', title='TurboGrafx-CD Artwork')
        self.ARTWORKDB_VECTREX = Database(db_id='chipster6502/artworkdb-vectrex', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/vectrex_box2d.json.zip', title='Vectrex Artwork')
        self.ARTWORKDB_VIRTUALBOY = Database(db_id='chipster6502/artworkdb-virtualboy', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/virtualboy_box2d.json.zip', title='Virtual Boy Artwork')
        self.ARTWORKDB_WONDERSWAN = Database(db_id='chipster6502/artworkdb-wonderswan', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/wonderswan_box2d.json.zip', title='WonderSwan Artwork')
        self.ARTWORKDB_WONDERSWANCOLOR = Database(db_id='chipster6502/artworkdb-wonderswancolor', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/wonderswancolor_box2d.json.zip', title='WonderSwan Color Artwork')

        # ARTWORK SCREENSHOTS (snap databases from MiSTer_artwork_pack/PACK_FORMAT.md)
        self.ARTWORKDB_3DO_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-3do-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/3do_snap.json.zip', title='3DO Screenshots')
        self.ARTWORKDB_ATARI5200_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-atari5200-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari5200_snap.json.zip', title='Atari 5200 Screenshots')
        self.ARTWORKDB_ATARI7800_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-atari7800-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari7800_snap.json.zip', title='Atari 7800 Screenshots')
        self.ARTWORKDB_AMIGACD32_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-amigacd32-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/amigacd32_snap.json.zip', title='Amiga CD32 Screenshots')
        self.ARTWORKDB_ARCADE_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-arcade-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-arcade/db/arcade_snap.json.zip', title='Arcade Screenshots')
        self.ARTWORKDB_ATARI2600_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-atari2600-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari2600_snap.json.zip', title='Atari 2600 Screenshots')
        self.ARTWORKDB_ATARILYNX_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-atarilynx-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atarilynx_snap.json.zip', title='Atari Lynx Screenshots')
        self.ARTWORKDB_CD_I_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-cd-i-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/cd-i_snap.json.zip', title='CD-i Screenshots')
        self.ARTWORKDB_COLECO_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-coleco-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/coleco_snap.json.zip', title='Coleco Screenshots')
        self.ARTWORKDB_FDS_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-fds-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/fds_snap.json.zip', title='FDS Screenshots')
        self.ARTWORKDB_GAMEBOY_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-gameboy-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gameboy_snap.json.zip', title='Game Boy Screenshots')
        self.ARTWORKDB_GBA_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-gba-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gba_snap.json.zip', title='GBA Screenshots')
        self.ARTWORKDB_GBC_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-gbc-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gbc_snap.json.zip', title='Game Boy Color Screenshots')
        self.ARTWORKDB_GAMEGEAR_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-gamegear-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/gamegear_snap.json.zip', title='Game Gear Screenshots')
        self.ARTWORKDB_GENESIS_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-genesis-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/genesis_snap.json.zip', title='Genesis Screenshots')
        self.ARTWORKDB_INTELLIVISION_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-intellivision-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/intellivision_snap.json.zip', title='Intellivision Screenshots')
        self.ARTWORKDB_JAGUAR_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-jaguar-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/jaguar_snap.json.zip', title='Jaguar Screenshots')
        self.ARTWORKDB_MEGACD_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-megacd-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/megacd_snap.json.zip', title='Mega CD Screenshots')
        self.ARTWORKDB_N64_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-n64-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/n64_snap.json.zip', title='N64 Screenshots')
        self.ARTWORKDB_NEOGEO_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-neogeo-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeo_snap.json.zip', title='Neo Geo Screenshots')
        self.ARTWORKDB_NES_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-nes-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_snap.json.zip', title='NES Screenshots')
        self.ARTWORKDB_NEOGEO_CD_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-neogeo-cd-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeo-cd_snap.json.zip', title='Neo Geo CD Screenshots')
        self.ARTWORKDB_NEOGEOPOCKET_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-neogeopocket-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeopocket_snap.json.zip', title='Neo Geo Pocket Screenshots')
        self.ARTWORKDB_NEOGEOPOCKET_COLOR_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-neogeopocket-color-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeopocket-color_snap.json.zip', title='Neo Geo Pocket Color Screenshots')
        self.ARTWORKDB_ODYSSEY2_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-odyssey2-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/odyssey2_snap.json.zip', title='Odyssey 2 Screenshots')
        self.ARTWORKDB_PSX_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-psx-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sony/db/psx_snap.json.zip', title='PSX Screenshots')
        self.ARTWORKDB_S32X_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-s32x-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/s32x_snap.json.zip', title='Sega 32X Screenshots')
        self.ARTWORKDB_SG_1000_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-sg-1000-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/sg-1000_snap.json.zip', title='SG-1000 Screenshots')
        self.ARTWORKDB_SMS_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-sms-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/sms_snap.json.zip', title='SMS Screenshots')
        self.ARTWORKDB_SNES_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-snes-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/snes_snap.json.zip', title='SNES Screenshots')
        self.ARTWORKDB_SATELLAVIEW_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-satellaview-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/satellaview_snap.json.zip', title='Satellaview Screenshots')
        self.ARTWORKDB_SATURN_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-saturn-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/saturn_snap.json.zip', title='Saturn Screenshots')
        self.ARTWORKDB_SUPERGRAFX_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-supergrafx-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/supergrafx_snap.json.zip', title='SuperGrafx Screenshots')
        self.ARTWORKDB_TGFX16_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-tgfx16-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/tgfx16_snap.json.zip', title='TurboGrafx-16 Screenshots')
        self.ARTWORKDB_TGFX16_CD_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-tgfx16-cd-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/tgfx16-cd_snap.json.zip', title='TurboGrafx-CD Screenshots')
        self.ARTWORKDB_VECTREX_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-vectrex-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/vectrex_snap.json.zip', title='Vectrex Screenshots')
        self.ARTWORKDB_VIRTUALBOY_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-virtualboy-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/virtualboy_snap.json.zip', title='Virtual Boy Screenshots')
        self.ARTWORKDB_WONDERSWAN_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-wonderswan-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/wonderswan_snap.json.zip', title='WonderSwan Screenshots')
        self.ARTWORKDB_WONDERSWANCOLOR_SCREENSHOTS = Database(db_id='chipster6502/artworkdb-wonderswancolor-screenshots', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/wonderswancolor_snap.json.zip', title='WonderSwan Color Screenshots')

        # ARTWORK TITLE SCREENS (title databases from MiSTer_artwork_pack/PACK_FORMAT.md)
        self.ARTWORKDB_3DO_TITLES = Database(db_id='chipster6502/artworkdb-3do-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/3do_title.json.zip', title='3DO Title Screens')
        self.ARTWORKDB_ATARI5200_TITLES = Database(db_id='chipster6502/artworkdb-atari5200-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari5200_title.json.zip', title='Atari 5200 Title Screens')
        self.ARTWORKDB_ATARI7800_TITLES = Database(db_id='chipster6502/artworkdb-atari7800-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari7800_title.json.zip', title='Atari 7800 Title Screens')
        self.ARTWORKDB_AMIGACD32_TITLES = Database(db_id='chipster6502/artworkdb-amigacd32-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/amigacd32_title.json.zip', title='Amiga CD32 Title Screens')
        self.ARTWORKDB_ARCADE_TITLES = Database(db_id='chipster6502/artworkdb-arcade-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-arcade/db/arcade_title.json.zip', title='Arcade Title Screens')
        self.ARTWORKDB_ATARI2600_TITLES = Database(db_id='chipster6502/artworkdb-atari2600-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atari2600_title.json.zip', title='Atari 2600 Title Screens')
        self.ARTWORKDB_ATARILYNX_TITLES = Database(db_id='chipster6502/artworkdb-atarilynx-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/atarilynx_title.json.zip', title='Atari Lynx Title Screens')
        self.ARTWORKDB_CD_I_TITLES = Database(db_id='chipster6502/artworkdb-cd-i-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/cd-i_title.json.zip', title='CD-i Title Screens')
        self.ARTWORKDB_COLECO_TITLES = Database(db_id='chipster6502/artworkdb-coleco-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/coleco_title.json.zip', title='Coleco Title Screens')
        self.ARTWORKDB_FDS_TITLES = Database(db_id='chipster6502/artworkdb-fds-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/fds_title.json.zip', title='FDS Title Screens')
        self.ARTWORKDB_GAMEBOY_TITLES = Database(db_id='chipster6502/artworkdb-gameboy-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gameboy_title.json.zip', title='Game Boy Title Screens')
        self.ARTWORKDB_GBA_TITLES = Database(db_id='chipster6502/artworkdb-gba-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gba_title.json.zip', title='GBA Title Screens')
        self.ARTWORKDB_GBC_TITLES = Database(db_id='chipster6502/artworkdb-gbc-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-handhelds/db/gbc_title.json.zip', title='Game Boy Color Title Screens')
        self.ARTWORKDB_GAMEGEAR_TITLES = Database(db_id='chipster6502/artworkdb-gamegear-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/gamegear_title.json.zip', title='Game Gear Title Screens')
        self.ARTWORKDB_GENESIS_TITLES = Database(db_id='chipster6502/artworkdb-genesis-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/genesis_title.json.zip', title='Genesis Title Screens')
        self.ARTWORKDB_INTELLIVISION_TITLES = Database(db_id='chipster6502/artworkdb-intellivision-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/intellivision_title.json.zip', title='Intellivision Title Screens')
        self.ARTWORKDB_JAGUAR_TITLES = Database(db_id='chipster6502/artworkdb-jaguar-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-atari/db/jaguar_title.json.zip', title='Jaguar Title Screens')
        self.ARTWORKDB_MEGACD_TITLES = Database(db_id='chipster6502/artworkdb-megacd-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/megacd_title.json.zip', title='Mega CD Title Screens')
        self.ARTWORKDB_N64_TITLES = Database(db_id='chipster6502/artworkdb-n64-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/n64_title.json.zip', title='N64 Title Screens')
        self.ARTWORKDB_NEOGEO_TITLES = Database(db_id='chipster6502/artworkdb-neogeo-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeo_title.json.zip', title='Neo Geo Title Screens')
        self.ARTWORKDB_NES_TITLES = Database(db_id='chipster6502/artworkdb-nes-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_title.json.zip', title='NES Title Screens')
        self.ARTWORKDB_NEOGEO_CD_TITLES = Database(db_id='chipster6502/artworkdb-neogeo-cd-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeo-cd_title.json.zip', title='Neo Geo CD Title Screens')
        self.ARTWORKDB_NEOGEOPOCKET_TITLES = Database(db_id='chipster6502/artworkdb-neogeopocket-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeopocket_title.json.zip', title='Neo Geo Pocket Title Screens')
        self.ARTWORKDB_NEOGEOPOCKET_COLOR_TITLES = Database(db_id='chipster6502/artworkdb-neogeopocket-color-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-snk/db/neogeopocket-color_title.json.zip', title='Neo Geo Pocket Color Title Screens')
        self.ARTWORKDB_ODYSSEY2_TITLES = Database(db_id='chipster6502/artworkdb-odyssey2-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/odyssey2_title.json.zip', title='Odyssey 2 Title Screens')
        self.ARTWORKDB_PSX_TITLES = Database(db_id='chipster6502/artworkdb-psx-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sony/db/psx_title.json.zip', title='PSX Title Screens')
        self.ARTWORKDB_S32X_TITLES = Database(db_id='chipster6502/artworkdb-s32x-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/s32x_title.json.zip', title='Sega 32X Title Screens')
        self.ARTWORKDB_SG_1000_TITLES = Database(db_id='chipster6502/artworkdb-sg-1000-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/sg-1000_title.json.zip', title='SG-1000 Title Screens')
        self.ARTWORKDB_SMS_TITLES = Database(db_id='chipster6502/artworkdb-sms-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/sms_title.json.zip', title='SMS Title Screens')
        self.ARTWORKDB_SNES_TITLES = Database(db_id='chipster6502/artworkdb-snes-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/snes_title.json.zip', title='SNES Title Screens')
        self.ARTWORKDB_SATELLAVIEW_TITLES = Database(db_id='chipster6502/artworkdb-satellaview-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/satellaview_title.json.zip', title='Satellaview Title Screens')
        self.ARTWORKDB_SATURN_TITLES = Database(db_id='chipster6502/artworkdb-saturn-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-sega/db/saturn_title.json.zip', title='Saturn Title Screens')
        self.ARTWORKDB_SUPERGRAFX_TITLES = Database(db_id='chipster6502/artworkdb-supergrafx-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/supergrafx_title.json.zip', title='SuperGrafx Title Screens')
        self.ARTWORKDB_TGFX16_TITLES = Database(db_id='chipster6502/artworkdb-tgfx16-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/tgfx16_title.json.zip', title='TurboGrafx-16 Title Screens')
        self.ARTWORKDB_TGFX16_CD_TITLES = Database(db_id='chipster6502/artworkdb-tgfx16-cd-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nec/db/tgfx16-cd_title.json.zip', title='TurboGrafx-CD Title Screens')
        self.ARTWORKDB_VECTREX_TITLES = Database(db_id='chipster6502/artworkdb-vectrex-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/vectrex_title.json.zip', title='Vectrex Title Screens')
        self.ARTWORKDB_VIRTUALBOY_TITLES = Database(db_id='chipster6502/artworkdb-virtualboy-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/virtualboy_title.json.zip', title='Virtual Boy Title Screens')
        self.ARTWORKDB_WONDERSWAN_TITLES = Database(db_id='chipster6502/artworkdb-wonderswan-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/wonderswan_title.json.zip', title='WonderSwan Title Screens')
        self.ARTWORKDB_WONDERSWANCOLOR_TITLES = Database(db_id='chipster6502/artworkdb-wonderswancolor-titles', db_url='https://raw.githubusercontent.com/chipster6502/artworkdb-misc/db/wonderswancolor_title.json.zip', title='WonderSwan Color Title Screens')

        # MANUALS
        self.MANUALSDB_3DO = Database(db_id='ajgowans/manualsdb-3do', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-3do/db/db.json.zip', title='3DO Manuals')
        self.MANUALSDB_ARCADIA2001 = Database(db_id='ajgowans/manualsdb-arcadia2001', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-arcadia2001/db/db.json.zip', title='Arcadia 2001 Manuals')
        self.MANUALSDB_ATARI2600 = Database(db_id='ajgowans/manualsdb-atari2600', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-atari2600/db/db.json.zip', title='Atari 2600 Manuals')
        self.MANUALSDB_ATARI5200 = Database(db_id='ajgowans/manualsdb-atari5200', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-atari5200/db/db.json.zip', title='Atari 5200 Manuals')
        self.MANUALSDB_ATARI7800 = Database(db_id='ajgowans/manualsdb-atari7800', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-atari7800/db/db.json.zip', title='Atari 7800 Manuals')
        self.MANUALSDB_ATARILYNX = Database(db_id='ajgowans/manualsdb-atarilynx', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-atarilynx/db/db.json.zip', title='Atari Lynx Manuals')
        self.MANUALSDB_ATARIXEGS = Database(db_id='ajgowans/manualsdb-atarixegs', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-atarixegs/db/db.json.zip', title='Atari XEGS Manuals')
        self.MANUALSDB_AVISION = Database(db_id='ajgowans/manualsdb-avision', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-avision/db/db.json.zip', title='AVision Manuals')
        self.MANUALSDB_BALLYASTROCADE = Database(db_id='ajgowans/manualsdb-ballyastrocade', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-ballyastrocade/db/db.json.zip', title='Bally Astrocade Manuals')
        self.MANUALSDB_BBCBRIDGE = Database(db_id='ajgowans/manualsdb-bbcbridge', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-bbcbridge/db/db.json.zip', title='BBC Bridge Manuals')
        self.MANUALSDB_CDI = Database(db_id='ajgowans/manualsdb-cdi', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-cdi/db/db.json.zip', title='CD-i Manuals')
        self.MANUALSDB_CHANNELF = Database(db_id='ajgowans/manualsdb-channelf', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-channelf/db/db.json.zip', title='Channel F Manuals')
        self.MANUALSDB_COLECOVISION = Database(db_id='ajgowans/manualsdb-colecovision', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-colecovision/db/db.json.zip', title='ColecoVision Manuals')
        self.MANUALSDB_CREATIVISION = Database(db_id='ajgowans/manualsdb-creativision', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-creativision/db/db.json.zip', title='CreatiVision Manuals')
        self.MANUALSDB_FDS = Database(db_id='ajgowans/manualsdb-fds', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-fds/db/db.json.zip', title='FDS Manuals')
        self.MANUALSDB_GAMEANDWATCH = Database(db_id='ajgowans/manualsdb-gameandwatch', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-gameandwatch/db/db.json.zip', title='Game & Watch Manuals')
        self.MANUALSDB_GAMEBOY = Database(db_id='ajgowans/manualsdb-gameboy', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-gameboy/db/db.json.zip', title='Game Boy Manuals')
        self.MANUALSDB_GAMEGEAR = Database(db_id='ajgowans/manualsdb-gamegear', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-gamegear/db/db.json.zip', title='Game Gear Manuals')
        self.MANUALSDB_GAMEDOTCOM = Database(db_id='ajgowans/manualsdb-gamedotcom', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-gamedotcom/db/db.json.zip', title='Game.com Manuals')
        self.MANUALSDB_GBA = Database(db_id='ajgowans/manualsdb-gba', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-gba/db/db.json.zip', title='GBA Manuals')
        self.MANUALSDB_GBC = Database(db_id='ajgowans/manualsdb-gbc', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-gbc/db/db.json.zip', title='Game Boy Color Manuals')
        self.MANUALSDB_INTELLIVISION = Database(db_id='ajgowans/manualsdb-intellivision', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-intellivision/db/db.json.zip', title='Intellivision Manuals')
        self.MANUALSDB_JAGUAR = Database(db_id='ajgowans/manualsdb-jaguar', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-jaguar/db/db.json.zip', title='Jaguar Manuals')
        self.MANUALSDB_JAGUARCD = Database(db_id='ajgowans/manualsdb-jaguarcd', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-jaguarcd/db/db.json.zip', title='Jaguar CD Manuals')
        self.MANUALSDB_LCDHANDHELDS = Database(db_id='ajgowans/manualsdb-lcdhandhelds', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-lcdhandhelds/db/db.json.zip', title='LCD Handhelds Manuals')
        self.MANUALSDB_LOOPY = Database(db_id='ajgowans/manualsdb-loopy', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-loopy/db/db.json.zip', title='Loopy Manuals')
        self.MANUALSDB_MEGADRIVE = Database(db_id='ajgowans/manualsdb-megadrive', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-megadrive/db/db.json.zip', title='Mega Drive Manuals')
        self.MANUALSDB_N64 = Database(db_id='ajgowans/manualsdb-n64', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-n64/db/db.json.zip', title='N64 Manuals')
        self.MANUALSDB_NEOGEOAES = Database(db_id='ajgowans/manualsdb-neogeoaes', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-neogeoaes/db/db.json.zip', title='Neo Geo AES Manuals')
        self.MANUALSDB_NEOGEOCD = Database(db_id='ajgowans/manualsdb-neogeocd', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-neogeocd/db/db.json.zip', title='Neo Geo CD Manuals')
        self.MANUALSDB_NES = Database(db_id='ajgowans/manualsdb-nes', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-nes/db/db.json.zip', title='NES Manuals')
        self.MANUALSDB_NGP = Database(db_id='ajgowans/manualsdb-ngp', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-ngp/db/db.json.zip', title='Neo Geo Pocket Manuals')
        self.MANUALSDB_NGPC = Database(db_id='ajgowans/manualsdb-ngpc', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-ngpc/db/db.json.zip', title='Neo Geo Pocket Color Manuals')
        self.MANUALSDB_ODYSSEY2 = Database(db_id='ajgowans/manualsdb-odyssey2', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-odyssey2/db/db.json.zip', title='Odyssey 2 Manuals')
        self.MANUALSDB_POCKETSTATION = Database(db_id='ajgowans/manualsdb-pocketstation', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-pocketstation/db/db.json.zip', title='PocketStation Manuals')
        self.MANUALSDB_POKEMONMINI = Database(db_id='ajgowans/manualsdb-pokemonmini', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-pokemonmini/db/db.json.zip', title='Pokemon Mini Manuals')
        self.MANUALSDB_PSX = Database(db_id='ajgowans/manualsdb-psx', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-psx/db/db.json.zip', title='PSX Manuals')
        self.MANUALSDB_PYUUTAJR = Database(db_id='ajgowans/manualsdb-pyuutajr', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-pyuutajr/db/db.json.zip', title='Pyuuta Jr Manuals')
        self.MANUALSDB_RCASTUDIO = Database(db_id='ajgowans/manualsdb-rcastudio', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-rcastudio/db/db.json.zip', title='RCA Studio II Manuals')
        self.MANUALSDB_SEGA32X = Database(db_id='ajgowans/manualsdb-sega32x', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-sega32x/db/db.json.zip', title='Sega 32X Manuals')
        self.MANUALSDB_SEGACD = Database(db_id='ajgowans/manualsdb-segacd', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-segacd/db/db.json.zip', title='Sega CD Manuals')
        self.MANUALSDB_SEGASATURN = Database(db_id='ajgowans/manualsdb-segasaturn', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-segasaturn/db/db.json.zip', title='Sega Saturn Manuals')
        self.MANUALSDB_SEGASG1000 = Database(db_id='ajgowans/manualsdb-segasg1000', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-segasg1000/db/db.json.zip', title='Sega SG-1000 Manuals')
        self.MANUALSDB_SMS = Database(db_id='ajgowans/manualsdb-sms', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-sms/db/db.json.zip', title='SMS Manuals')
        self.MANUALSDB_SNES = Database(db_id='ajgowans/manualsdb-snes', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-snes/db/db.json.zip', title='SNES Manuals')
        self.MANUALSDB_SUPERACAN = Database(db_id='ajgowans/manualsdb-superacan', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-superacan/db/db.json.zip', title="Super A'can Manuals")
        self.MANUALSDB_SUPERVISION = Database(db_id='ajgowans/manualsdb-supervision', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-supervision/db/db.json.zip', title='Supervision Manuals')
        self.MANUALSDB_TURBOGRAFX16 = Database(db_id='ajgowans/manualsdb-turbografx16', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-turbografx16/db/db.json.zip', title='TurboGrafx-16 Manuals')
        self.MANUALSDB_TURBOGRAFXCD = Database(db_id='ajgowans/manualsdb-turbografxcd', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-turbografxcd/db/db.json.zip', title='TurboGrafx CD Manuals')
        self.MANUALSDB_VC4000 = Database(db_id='ajgowans/manualsdb-vc4000', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-vc4000/db/db.json.zip', title='VC 4000 Manuals')
        self.MANUALSDB_VECTREX = Database(db_id='ajgowans/manualsdb-vectrex', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-vectrex/db/db.json.zip', title='Vectrex Manuals')
        self.MANUALSDB_VIRTUALBOY = Database(db_id='ajgowans/manualsdb-virtualboy', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-virtualboy/db/db.json.zip', title='Virtual Boy Manuals')
        self.MANUALSDB_WONDERSWANC = Database(db_id='ajgowans/manualsdb-wonderswanc', db_url='https://raw.githubusercontent.com/ajgowans/manualsdb-wonderswanc/db/db.json.zip', title='WonderSwan Color Manuals')

    def all_dbs_list(self) -> List[Database]:
        return [db for field_name, db in self.__dict__.items() if not field_name.startswith('_')]

    def databases_by_ids(self) -> Dict[str, List[Database]]:
        result = {}
        for db in self.all_dbs_list():
            if db.db_id not in result:
                result[db.db_id] = []

            result[db.db_id].append(db)
        return result

    def distribution_mister_forks(self) -> Dict[str, Database]:
        # Order matters: the Settings Screen toggles through these keys in this sequence.
        return {
            'pinned_linux': self.MISTER_PINNED_LINUX_DISTRIBUTION_MISTER,
            'devel': self.MISTER_DEVEL_DISTRIBUTION_MISTER,
            'db9': self.MISTER_DB9_DISTRIBUTION_MISTER,
            'aitorgomez': self.MISTER_AITORGOMEZ_DISTRIBUTION_MISTER,
        }

    def db_distribution_mister_by_encc_forks(self, encc_forks: str) -> Database:
        forks = self.distribution_mister_forks()
        return forks.get(encc_forks, forks[DEFAULT_ENCC_FORKS])

    def encc_forks_by_distribution_mister_db_url(self, db_url: Optional[str]) -> str:
        if db_url is not None:
            db_url = db_url.lower()
            for encc_forks, db in self.distribution_mister_forks().items():
                if db_url == db.db_url.lower():
                    return encc_forks

        return DEFAULT_ENCC_FORKS

    def should_download_beta_cores(self, db_url: Optional[str], jt_filter: Optional[str]) -> bool:
        if db_url is None:
            db_url = self.JTCORES.db_url
        if db_url.lower() == DB_URL_JTPREMIUM_DEPRECATED.lower():
            return True
        elif jt_filter is not None and '!jtbeta' not in jt_filter.replace(' ', '').lower():
            return True

        return False

    def db_jtcores_by_download_beta_cores(self, download_beta_cores: bool) -> Database:
        return self.JTCORES.with_title(self.JTCORES.title + ' (+betas)') if download_beta_cores else self.JTCORES

    def dbs_to_model_variables_pairs(self) -> List[Tuple[str, List[Database]]]:
        mapping = self.databases_by_ids()
        return [(variable, mapping[db_id]) for variable, db_id in db_ids_to_model_variable_pairs()]

    def db_names_txt_by_locale(self, region: str, char_code: str, sort_code: str) -> Database:
        return self._names_dict.get(region, {}).get(char_code, {}).get(sort_code, self.NAMES_CHAR18_COMMON_JP_TXT)

    def db_arcade_names_txt_by_locale(self, region: str) -> Database:
        return self._arcade_names_dict.get(region, self.ARCADE_NAMES_JP_TXT)

    def names_locale_by_db_url(self, db_url: Optional[str]) -> tuple[str, str, str]:
        names_dict = self._names_dict
        for region in names_dict:
            for char_code in names_dict[region]:
                for sort_code, db in names_dict[region][char_code].items():
                    if db_url == db.db_url:
                        return region, char_code, sort_code

        if db_url == self.NAMES_CHAR18_COMMON_JP_TXT.db_url:
            raise ValueError('Could not find a value for DB_NAMES_CHAR18_COMMON_JP_TXT')

        return self.names_locale_by_db_url(self.NAMES_CHAR18_COMMON_JP_TXT.db_url)

    @property
    def _names_dict(self): return {
        'JP': {
            'CHAR18': {
                'Common': self.NAMES_CHAR18_COMMON_JP_TXT,
                'Manufacturer': self.NAMES_CHAR18_MANUFACTURER_JP_TXT
            },
            'CHAR28': {
                'Common': self.NAMES_CHAR28_COMMON_JP_TXT,
                'Manufacturer': self.NAMES_CHAR28_MANUFACTURER_JP_TXT
            }
        },
        'US': {
            'CHAR18': {
                'Common': self.NAMES_CHAR18_COMMON_US_TXT,
                'Manufacturer': self.NAMES_CHAR18_MANUFACTURER_US_TXT
            },
            'CHAR28': {
                'Common': self.NAMES_CHAR28_COMMON_US_TXT,
                'Manufacturer': self.NAMES_CHAR28_MANUFACTURER_US_TXT
            }
        },
        'EU': {
            'CHAR18': {
                'Common': self.NAMES_CHAR18_COMMON_EU_TXT,
                'Manufacturer': self.NAMES_CHAR18_MANUFACTURER_EU_TXT
            },
            'CHAR28': {
                'Common': self.NAMES_CHAR28_COMMON_EU_TXT,
                'Manufacturer': self.NAMES_CHAR28_MANUFACTURER_EU_TXT
            },
            'CHAR54': {
                'Manufacturer': self.NAMES_CHAR54_MANUFACTURER_EU_TXT
            }
        }
    }

    @property
    def _arcade_names_dict(self): return {
        'JP': self.ARCADE_NAMES_JP_TXT,
        'US': self.ARCADE_NAMES_US_TXT,
        'EU': self.ARCADE_NAMES_EU_TXT
    }

ALL_DB_IDS: dict[str, str] = {name: db.db_id for name, db in AllDBs().__dict__.items() if not name.startswith('_') and isinstance(db, Database)}

MIRROR_MYSTICAL_REALM_ORG = 'mysticalrealm'
MIRROR_ANDI_BR = 'andi_br'

def all_mirrors(): return (
    MIRROR_MYSTICAL_REALM_ORG,
    MIRROR_ANDI_BR,
)

class AllDBsMysticalRealmOrgMirror(AllDBs):
    def __init__(self):
        super().__init__()

        githubusercontent_domain = 'https://raw.githubusercontent.com/'

        for name, db in self.__dict__.items():
            if name.startswith('_'):
                continue

            if isinstance(db, Database):
                res_path: str
                if db.db_url.startswith(githubusercontent_domain):
                    res_path = db.db_url[len(githubusercontent_domain):]
                else:
                    parsed = urlparse(db.db_url)
                    res_path = parsed.netloc + parsed.path

                db.db_url = 'https://uam-mirror.mysticalrealm.org/' + res_path

class AllDBsAndiBr(AllDBs):
    def __init__(self):
        super().__init__()

        for db in self.all_dbs_list():
            db.db_url = 'https://mister.cc.cd/' + db.db_url

def all_dbs(mirror: Optional[str]) -> AllDBs:
    if not mirror or mirror == 'off':
        return AllDBs()

    if mirror == MIRROR_MYSTICAL_REALM_ORG:
        return AllDBsMysticalRealmOrgMirror()

    if mirror == MIRROR_ANDI_BR:
        return AllDBsAndiBr()

    raise ValueError(f'Unknown mirror: {mirror}')

def changed_db_ids() -> Dict[str, str]:
    return {
        DB_ID_COIN_OP_COLLECTION_DEPRECATED: ALL_DB_IDS['COIN_OP_COLLECTION'],
        DB_ID_UBERYOJI_BOOT_ROMS_DEPRECATED: ALL_DB_IDS['UBERYOJI_BOOT_ROMS'],
    }

MANUALS_DB_ID_PREFIX = 'ajgowans/manualsdb-'
ARTWORK_DB_ID_PREFIX = 'chipster6502/artworkdb-'

def ajgowans_manualsdbs() -> List[Database]:
    dbs = AllDBs()
    return [getattr(dbs, name) for name, db_id in ALL_DB_IDS.items() if db_id.startswith(MANUALS_DB_ID_PREFIX)]

def chipster6502_artworkdbs() -> List[Database]:
    dbs = AllDBs()
    return [getattr(dbs, name) for name, db_id in ALL_DB_IDS.items() if db_id.startswith(ARTWORK_DB_ID_PREFIX)]

# Screenshot and title packs use the box art db_id plus '-<pack>', and have no styles.
def is_chipster6502_artwork_box_db_id(db_id: str) -> bool:
    lower_id = db_id.lower()
    if not lower_id.startswith(ARTWORK_DB_ID_PREFIX):
        return False

    return not any(lower_id.endswith(f'-{pack}') for pack in CHIPSTER6502_ARTWORK_PACKS)

def chipster6502_artwork_box_dbs() -> List[Database]:
    return [db for db in chipster6502_artworkdbs() if is_chipster6502_artwork_box_db_id(db.db_id)]

def chipster6502_artwork_pack_dbs(pack: str) -> List[Database]:
    if pack not in CHIPSTER6502_ARTWORK_PACKS:
        raise ValueError(f'Unknown artwork pack: {pack}')

    return [db for db in chipster6502_artworkdbs() if db.db_id.endswith(f'-{pack}')]

def chipster6502_artwork_db_with_style(db: Database, style: str) -> Database:
    if style not in CHIPSTER6502_ARTWORK_STYLES:
        raise ValueError(f'Unknown artwork style: {style}')

    expected_suffix = f'_{CHIPSTER6502_ARTWORK_DEFAULT_STYLE}.json.zip'
    if not db.db_url.lower().endswith(expected_suffix):
        raise ValueError(f'Artwork database URL does not end in {expected_suffix}: {db.db_url}')

    return Database(
        db_id=db.db_id,
        db_url=db.db_url[:-len(expected_suffix)] + f'_{style}.json.zip',
        title=db.title,
    )

def chipster6502_artwork_style_from_db_url(db_url: Optional[str]) -> str:
    normalized = (db_url or '').lower().split('?', 1)[0]
    for style in CHIPSTER6502_ARTWORK_STYLES:
        if normalized.endswith(f'_{style}.json.zip'):
            return style
    return CHIPSTER6502_ARTWORK_DEFAULT_STYLE

def removed_db_ids() -> dict[str, str]:
    return {
        'n64_dev': 'https://raw.githubusercontent.com/RobertPeip/Mister64/db/db.json.zip',
        'misteraddons/reflexadapt': 'https://github.com/misteraddons/Reflex-Adapt/raw/main/reflexadapt.json.zip',
        'RGarciaLago/Wallpaper_Collection': 'https://raw.githubusercontent.com/RGarciaLago/Wallpaper_Collection/db/db.json.zip'
    }

def ids_sequence() -> List[str]:
    result = []
    accounting = set()
    for field, db_id in ALL_DB_IDS.items():
        if field.startswith('_') or db_id in accounting:
            continue

        result.append(db_id)
        accounting.add(db_id)

    return result

def db_ids_to_model_variable_pairs() -> List[Tuple[str, str]]:
    return [(_old_ini_variables_to_db_ids[db_id] if db_id in _old_ini_variables_to_db_ids else db_id, db_id) for db_id in ids_sequence()]

def model_variables_by_db_id() -> Dict[str, str]:
    return {db_id: variable for variable, db_id in db_ids_to_model_variable_pairs()}

def db_ids_by_model_variables() -> Dict[str, str]:
    return {variable: db_id for variable, db_id in db_ids_to_model_variable_pairs()}

# Old INI variables mapped to DB IDs
_old_ini_variables_to_db_ids = {
    DB_ID_DISTRIBUTION_MISTER: "main_updater",
    ALL_DB_IDS['JTCORES']: "jotego_updater",
    ALL_DB_IDS['THEYPSILON_UNOFFICIAL_DISTRIBUTION']: "unofficial_updater",
    ALL_DB_IDS['LLAPI_FOLDER']: "llapi_updater",
    ALL_DB_IDS['COIN_OP_COLLECTION']: "coin_op_collection_downloader",
    ALL_DB_IDS['ARCADE_OFFSET_FOLDER']: "arcade_offset_downloader",
    ALL_DB_IDS['TTY2OLED_FILES']: "tty2oled_files_downloader",
    ALL_DB_IDS['I2C2OLED_FILES']: "i2c2oled_files_downloader",
    ALL_DB_IDS['MISTERSAM_FILES']: "mistersam_files_downloader",
    ALL_DB_IDS['BIOS']: "bios_getter",
    ALL_DB_IDS['ARCADE_ROMS']: "arcade_roms_db_downloader",
    DB_ID_NAMES_TXT: "names_txt_updater",
}
