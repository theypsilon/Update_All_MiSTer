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

from update_all.store_migrator import Migration


def migrations() -> list[Migration]:
    return [migration_v1, migration_v2, migration_v3, migration_v4, migration_v5, migration_v6, migration_v7, migration_v8, migration_v9, migration_v10, migration_v11, migration_v12, migration_v13, migration_v14, migration_v15, migration_v16, migration_v17]

def migration_v1(local_store) -> None:
    """create arcade_names_txt field"""

    local_store['introduced_arcade_names_txt'] = False
    local_store['_dirty'] = True

def migration_v2(local_store) -> None:
    """create arcade_names_txt field"""

    local_store['pocket_firmware_update'] = False
    local_store['pocket_backup'] = False
    local_store['_dirty'] = True

def migration_v3(local_store) -> None:
    """create summary screen field"""

    local_store['log_viewer'] = True

def migration_v4(local_store) -> None:
    """create timeline_after_logs field"""

    local_store['timeline_after_logs'] = True

def migration_v5(local_store) -> None:
    """create mirror setting and log viewer theme flag fields"""

    local_store['mirror'] = ''  # Selected mirror ID ('' / 'off' = no mirror)
    local_store['use_settings_screen_theme_in_log_viewer'] = True  # Allow log viewer to use Settings Screen theme

def migration_v6(local_store) -> None:
    """create overscan and accessibility_monochrome_ui fields"""

    local_store['overscan'] = 'small'
    local_store['monochrome_ui'] = False

def migration_v7(local_store) -> None:
    """create manuals selector state"""
    local_store['ajgowans_manuals_dbs_general_selector'] = False

def migration_v8(local_store) -> None:
    """create Zaparoo transition state"""
    local_store['introduced_related_database_ids'] = []
    local_store['zaparoo_frontend_default'] = False

def migration_v9(local_store) -> None:
    """move Zaparoo frontend setting to explicit active state"""
    if local_store['zaparoo_frontend_default'] is True:
        local_store['zaparoo_frontend_active'] = True

    del local_store['zaparoo_frontend_default']

def migration_v10(local_store) -> None:
    """remove Zaparoo frontend state from local store"""
    if 'zaparoo_frontend_active' in local_store:
        del local_store['zaparoo_frontend_active']

def migration_v11(local_store) -> None:
    """create RetroAccount JT beta auto-enable state"""
    local_store['allow_retroaccount_jt_beta_auto_enable'] = True

def migration_v12(local_store) -> None:
    """create artwork selector state"""
    local_store['chipster6502_artwork_dbs_general_selector'] = False

def migration_v13(local_store) -> None:
    """create artwork style state"""
    local_store['chipster6502_artwork_default_style'] = 'box2d'
    local_store['chipster6502_artwork_db_styles'] = {}

def migration_v14(local_store) -> None:
    """create pinned-Linux distribution transition flag, Coin-Op releases auto flag, and turn the JT beta allow flag into an auto flag"""
    local_store['introduced_pinned_linux_distribution_mister'] = False
    local_store['coin_op_collection_releases_auto'] = True
    local_store['jtcores_private_releases_auto'] = local_store.pop('allow_retroaccount_jt_beta_auto_enable', True)

def migration_v15(local_store) -> None:
    """create CIFS Scripts transition flag"""
    local_store['introduced_cifs_scripts'] = False

def migration_v16(local_store) -> None:
    """create artwork screenshots and titles selector state"""
    local_store['chipster6502_artwork_screenshots_dbs_general_selector'] = False
    local_store['chipster6502_artwork_titles_dbs_general_selector'] = False

def migration_v17(local_store) -> None:
    """create advisories and news fields"""
    local_store['advisories'] = {'ack': [], 'enabled': True}
    local_store['news'] = {'seen': 0, 'enabled': True}
