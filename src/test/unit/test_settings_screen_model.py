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
import datetime
import json
import re
import unittest
from copy import deepcopy
from unittest.mock import Mock

from test.ui_model_test_utils import special_navigate_targets, gather_target_variables, \
    gather_formatter_declarations, gather_target_formatters, \
    gather_navigate_targets, gather_section_names, gather_all_nodes, ensure_node_is_correct, \
    gather_effect_chains, is_terminal_effect, gather_conditions
from test.update_all_service_tester import default_databases, UiContextStub, StoreMigratorTester
from update_all.config_reader import Config
from update_all.databases import model_variables_by_db_id, db_ids_by_model_variables, AllDBs, all_dbs, \
    MIRROR_ANDI_BR, MIRROR_MYSTICAL_REALM_ORG, chipster6502_artwork_box_dbs, chipster6502_artwork_pack_dbs, removed_db_ids
from update_all.settings_screen_model import settings_screen_model, uninstall_db_action, uninstall_db_action_for_id, \
    uninstall_db_action_manuals, uninstall_db_action_artwork, _ARTWORK_DATABASES, \
    _ADVISORIES, _advisories_section, _NEWS, _news_section, _NOTIFICATIONS_LAST_LINE
from update_all.ui_engine import EffectChain, Interpolator, UiApplication, UiContext, UiRuntime, UiSection, \
    UiSectionFactory, execute_ui_engine, _EffectResolver, _Interpolator
from update_all.ui_engine_dialog_application import DialogSectionFactory, UiDialogDrawer
from update_all.local_store import LocalStore
from update_all.mister_ini_edits import parse_mister_ini_add, parse_mister_ini_del
from update_all.store_migrator import make_new_local_store, news_seen_before
from update_all.ui_model_utilities import gather_variable_declarations, dynamic_convert_string, expand_type, \
    gather_effects_by_type, Key


_HYBRID_CORE_TITLES = {
    '# MiSTer Frontier',
    '# DreamSTer',
    '# NDS4MiSTer',
    '# Sonic Mania MiSTer',
    '# MiSTer Duke3D',
    '# MiSTer Quake',
    '# Diablo MiSTer',
    '# NBlood MiSTer',
    '# Maldita Castilla MiSTer',
    '# Solarus MiSTer',
    '# 3S-ARM',
}

# These databases live in Tools & Scripts and follow the same info + enable
# confirmation conventions, whether they install ARM apps or a utility core.
_TOOLS_DATABASE_TITLES = {
    '# MiSTer Hi-Fi',
    '# MiSTerFin',
    '# MiSTer DVD',
    '# Disc Tools',
    '# CIFS Scripts',
    '# Shmup Deck',
    '# MiSTer Monitor',
}

_SOFTWARE_DATABASE_TITLES = _HYBRID_CORE_TITLES | _TOOLS_DATABASE_TITLES

_FILE_DEPENDENT_CORE_PATHS = {
    '# Paprium MegaDrive': ('MultiDatabases/paprium', ('games/PapriumMD/Paprium.md',)),
    '# MegaVGMDrive': ('MultiDatabases/megavgmdrive', ('games/MegaVGMDrive/',)),
    '# DreamSTer': ('MultiDatabases/dreamster', ('games/Dreamcast/',)),
    '# NDS4MiSTer': ('nds4mister', ('games/NDS/',)),
    '# Sonic Mania MiSTer': ('MultiDatabases/sonic-mania', ('games/sonic-mania/Data.rsdk',)),
    '# MiSTer Duke3D': ('MultiDatabases/duke3d', ('games/DUKE3D/duke3d.grp',)),
    '# MiSTer Quake': ('MultiDatabases/mister-quake', ('games/quake/id1/',)),
    '# Diablo MiSTer': ('MultiDatabases/diablo', ('games/Diablo/',)),
    '# NBlood MiSTer': ('MultiDatabases/nblood', ('games/NBlood/',)),
    '# Solarus MiSTer': ('MultiDatabases/solarus', ('games/Solarus/quests/', 'Scripts/Solarus.sh')),
    '# 3S-ARM': ('MultiDatabases/3s-arm', ('games/mame/', 'games/3s-arm/resources/SF33RD.AFS')),
    '# MiSTer Frontier': (
        'MiSTerOrganize/MiSTer_Frontier',
        ('games/PICO-8/Carts/', 'games/OpenBOR/Paks/', 'Scripts/Install_MiSTer_Frontier.sh'),
    ),
    # Hi-Fi reads music from anywhere on the SD card or a USB drive, so its confirmation
    # has no path to show. Its network share config is optional and left to the tool.
    '# MiSTer Hi-Fi': ('MultiDatabases/mister-hifi', ()),
    '# MiSTerFin': ('MultiDatabases/misterfin', ('misterfin/jellyfin.conf',)),
    # MiSTer DVD needs user-supplied media and, for physical discs, a USB DVD drive.
    '# MiSTer DVD': ('MultiDatabases/mister-dvd', ()),
    # Disc Tools needs an optical drive and blank discs rather than files on the card,
    # so its confirmation states hardware instead of a path.
    '# Disc Tools': ('MultiDatabases/disc-tools', ()),
    '# CIFS Scripts': ('MultiDatabases/cifs-scripts', ('Scripts/cifs_mount.ini',)),
    # Shmup Deck runs on the games already installed, so its confirmation states the
    # always-on service footprint and the first-run launcher step instead of a path.
    '# Shmup Deck': ('MultiDatabases/shmup-deck', ()),
    # MiSTer Monitor needs an external flashed display rather than files on the card,
    # and its launcher performs its own setup on the first run, so its confirmation
    # states the screen requirement and the first-run instruction instead of a path.
    '# MiSTer Monitor': ('chipster6502/MiSTer_monitor_DB', ()),
}

# Maldita Castilla ships its complete game, so it is not file dependent: its enable
# confirmation welcomes instead of warns and preselects Yes rather than No.
_SOFTWARE_DATABASE_VARIABLES = {
    '# Maldita Castilla MiSTer': 'MultiDatabases/maldita-castilla',
    **{title: variable for title, (variable, _paths) in _FILE_DEPENDENT_CORE_PATHS.items()},
}

_HYBRID_CORE_OUTSIDE_FPGA_DESCRIPTIONS = {
    '# DreamSTer': "DreamSTer is an experimental Dreamcast emulator that runs the console's processor in software and renders its graphics in the FPGA.",
    '# NDS4MiSTer': "NDS4MiSTer is an experimental Nintendo DS core that runs the DS processors and sound in the FPGA, while MiSTer's ARM processor renders the graphics, with FPGA acceleration for part of the 3D.",
    '# Sonic Mania MiSTer': 'Sonic Mania runs as a native recompilation of its reverse-engineered engine, in software rather than in the FPGA.',
    '# MiSTer Duke3D': 'MiSTer Duke3D is a native engine port that runs in software rather than in the FPGA.',
    '# MiSTer Quake': 'MiSTer Quake is a native engine port that runs in software rather than in the FPGA.',
    '# Diablo MiSTer': 'Diablo MiSTer runs the DevilutionX engine port of Diablo and Hellfire in software rather than in the FPGA.',
    '# NBlood MiSTer': 'NBlood is a Blood source port that runs in software rather than in the FPGA.',
    '# Maldita Castilla MiSTer': "Maldita Castilla MiSTer runs Locomalito's arcade action game on MiSTer's ARM processor, while a custom FPGA core accelerates its graphics.",
    '# Solarus MiSTer': 'Solarus MiSTer runs the Solarus 2D action-RPG engine in software rather than in the FPGA.',
    '# 3S-ARM': '3S-ARM is a native port of Street Fighter III: 3rd Strike that runs in software rather than in the FPGA.',
    '# MiSTer Frontier': "MiSTer Frontier's PICO-8 emulator and OpenBOR engine ports run in software rather than in the FPGA.",
}

# Tools & Scripts entries skip the outside-FPGA framing of the Hybrid Cores menu;
# their authoritative first line just states what the tool is.
_TOOLS_DATABASE_DESCRIPTIONS = {
    '# MiSTer Hi-Fi': 'MiSTer Hi-Fi is a controller-first music player.',
    '# MiSTerFin': 'MiSTerFin is a Jellyfin media client.',
    '# MiSTer DVD': 'MiSTer DVD is an FPGA DVD-Video player.',
    '# Disc Tools': 'Disc Tools is a disc ripping and burning utility.',
    '# CIFS Scripts': 'CIFS Scripts are the official scripts that mount a network share on your MiSTer.',
    '# Shmup Deck': "Shmup Deck is a flyer-wall launcher for shoot 'em ups, served from your MiSTer to your phone.",
    '# MiSTer Monitor': "MiSTer Monitor shows your MiSTer's live status on a separate screen.",
}

_SOFTWARE_DATABASE_DESCRIPTIONS = {**_HYBRID_CORE_OUTSIDE_FPGA_DESCRIPTIONS, **_TOOLS_DATABASE_DESCRIPTIONS}

# Every database entry that explains itself must credit whoever maintains it, both in
# its info message and in its enable confirmation when it has one.
# Entries whose Info credits the Patreon page that gates their private releases, instead of a maintainer.
_PATREON_GATED_ENTRIES = {
    '# Install Private Releases': 'Check patreon.com/jotego',
    '# Releases': 'Check patreon.com/atrac17',
}

_DATABASE_MAINTAINERS = {
    '# Game Artwork DBs': 'chipster6502',
    '# Game Manuals (EN) DBs': 'Moondandy',
    '# Uberyoji Boot ROMs': 'uberyoji',
    '# RetroAchievements Cores': 'odelot',
    '# Physical CD Support': 'Anime0t4ku',
    '# Unofficial Distribution': 'theypsilon',
    '# Arcade Offset': 'Toya',
    '# LLAPI Forks Folder': 'MiSTer-LLAPI',
    '# Y/C Builds': 'MikeS11',
    '# Paprium MegaDrive': 'thekoalakoa',
    '# MMS2 GB Core': 'Heber-co-uk',
    '# Alt Cores': 'Moondandy',
    '# Dual RAM Console Cores': 'TheJesusFish',
    '# MegaVGMDrive': 'dai-VGM',
    '# DreamSTer': 'skmp',
    '# NDS4MiSTer': 'SplashDev88',
    '# Sonic Mania MiSTer': 'kimchiman52',
    '# MiSTer Duke3D': 'neofreno',
    '# MiSTer Quake': 'neofreno',
    '# Diablo MiSTer': 'Meathax',
    '# NBlood MiSTer': 'Meathax',
    '# Maldita Castilla MiSTer': 'gmcnaught',
    '# Solarus MiSTer': 'gmcnaught',
    '# 3S-ARM': 'kimchiman52',
    '# MiSTer Frontier': 'MiSTerOrganize',
    '# 240p Test Suites': 'Moondandy',
    '# CIFS Scripts': 'MiSTer-devel',
    '# MiSTer Hi-Fi': 'Anime0t4ku',
    '# MiSTerFin': 'puddingstudio',
    '# MiSTer DVD': 'owenb321',
    '# Disc Tools': 'Anime0t4ku',
    '# Shmup Deck': 'searchsolved',
    '# MiSTer Monitor': 'chipster6502',
    '# Stock MiSTer UI': 'Sorgelig',
    '# Zaparoo': 'wizzo',
    '# Zaparoo Frontend': 'wizzo',
    '# Degauss': 'giancarloerra',
}

_FILE_DEPENDENT_CORE_EXPERIENCE_PHRASES = {
    '# Paprium MegaDrive': "lets you play Paprium from MiSTer's main menu",
    '# MegaVGMDrive': 'hardware jukebox',
    '# DreamSTer': 'browse and launch supported Dreamcast games',
    '# NDS4MiSTer': 'play Nintendo DS games with both screens',
    '# Sonic Mania MiSTer': 'launch and play Sonic Mania',
    '# MiSTer Duke3D': 'launch and play Duke Nukem 3D',
    '# MiSTer Quake': 'launch and play Quake',
    '# Diablo MiSTer': 'play the full Diablo and Hellfire campaigns with your own game data',
    '# NBlood MiSTer': 'launch and play Blood',
    '# Solarus MiSTer': 'play Solarus quests',
    '# 3S-ARM': 'launch and play Street Fighter III: 3rd Strike',
    '# MiSTer Frontier': 'launch PICO-8 carts and legacy or modern OpenBOR games',
    '# MiSTer Hi-Fi': 'play MP3, FLAC, WAV, Ogg Vorbis and M4A files',
    '# MiSTerFin': 'browse and play your Jellyfin library',
    '# MiSTer DVD': 'play decrypted DVD ISOs, VCDs and SVCDs',
    '# Disc Tools': 'rip physical CDs to BIN/CUE or CHD',
    '# CIFS Scripts': 'load games from a CIFS/SMB share on your NAS or PC',
    '# Shmup Deck': 'browse more than 300 arcade shooters as a flyer wall on your phone',
    '# MiSTer Monitor': "artwork, RetroAchievements progress, and live system stats",
}

_FILE_DEPENDENT_CORE_MANUAL_CONTENT_PHRASES = {
    '# Paprium MegaDrive': 'add your own copy of Paprium manually',
    '# MegaVGMDrive': 'manually add the VGM music files',
    '# DreamSTer': 'add Dreamcast BIOS and game files manually',
    '# NDS4MiSTer': 'manually add your own uncompressed Nintendo DS games',
    '# Sonic Mania MiSTer': 'manually add game data from your own Sonic Mania installation',
    '# MiSTer Duke3D': 'manually add game data from your own Duke Nukem 3D installation',
    '# MiSTer Quake': 'manually add game data from your own Quake installation',
    '# Diablo MiSTer': 'manually add game data from your own Diablo and Hellfire installations',
    '# NBlood MiSTer': 'manually add game data from your own Blood: Fresh Supply installation',
    '# Solarus MiSTer': 'manually add the quests you want to play',
    '# 3S-ARM': 'manually add the sfiii3.zip arcade romset',
    '# MiSTer Frontier': 'manually add the PICO-8 carts and OpenBOR game modules',
    '# MiSTer Hi-Fi': 'manually add the music you want to play',
    '# MiSTerFin': 'manually supply your own jellyfin.conf',
    '# MiSTer DVD': 'manually supply your own DVD, VCD, SVCD or ISO media',
    '# Disc Tools': 'manually supply an optical drive, and writable discs for burning',
    '# CIFS Scripts': 'manually supply your own cifs_mount.ini',
    '# Shmup Deck': "Run the shmup_deck script once from MiSTer's Scripts folder",
    '# MiSTer Monitor': 'get a compatible screen',
}


class TestSettingsScreenModel(unittest.TestCase):

    def setUp(self) -> None:
        self.model = settings_screen_model()

    def _retroaccount_entry(self, title: str) -> dict:
        return next(entry for entry in self.model['items']['retroaccount_account_menu']['entries'] if entry.get('title') == title)

    def test___there_are_some_navigate_nodes(self):
        nodes = [n for n in gather_all_nodes(self.model) if 'type' in n and n['type'] == 'navigate']
        self.assertGreater(len(nodes), len(self.model['items']))

    def test_all_navigate_nodes___have_no_invalid_targets(self):
        navigate_nodes = [n for n in gather_all_nodes(self.model) if 'type' in n and n['type'] == 'navigate']
        invalid_target_nodes = [n for n in navigate_nodes if n['target'] not in self.model['items'] and n['target'] not in special_navigate_targets()]

        self.assertEqual([], invalid_target_nodes)

    def test_main_variables___have_length_greater_than_5(self):
        self.assertGreater(len(gather_variable_declarations(self.model, "ua_ini")), 5)

    def test_ao_variables___have_length_greater_than_5(self):
        self.assertGreater(len(gather_variable_declarations(self.model, "ao_ini")), 5)

    def test_ao_variables___all_start_with_arcade_organizer_prefix_except_ao_toggle(self):
        ao_toggle = 'arcade_organizer'

        ao_vars = gather_variable_declarations(self.model, "ao_ini")
        with_prefix = [v for v in ao_vars if v.startswith("arcade_organizer_")]
        non_prefix = [v for v in ao_vars if v not in with_prefix]

        self.assertEqual(len(ao_vars) - 1, len(with_prefix))
        self.assertEqual([ao_toggle], non_prefix)

    def test_ao_variables_with_prefix___all_have_correct_rename_in_description(self):
        assertions = 0

        for variable, description in gather_variable_declarations(self.model, "ao_ini").items():
            if variable == "arcade_organizer":
                continue

            self.assertEqual(variable.replace("arcade_organizer_", ''), description['rename'])
            assertions += 1

        self.assertGreaterEqual(assertions, 1)

    def test_config_default_values___match_main_variables_default_values(self):
        config = Config()

        main_variables = gather_variable_declarations(self.model, "ua_ini")

        default_config_values = {variable: getattr(config, variable) for variable in main_variables if hasattr(config, variable)}
        for db_id, variable in model_variables_by_db_id().items():
            default_config_values[variable] = db_id in default_databases()

        default_model_main_values = {variable: dynamic_convert_string(description['default']) for variable, description in main_variables.items()}

        intersection = set(default_config_values) & set(default_model_main_values)

        self.assertGreaterEqual(len(intersection), 5)
        self.assertEqual({k: v for k, v in default_config_values.items() if k in intersection}, default_model_main_values)

    def test_all_database_variables_are_declared_in_the_model_except_update_all(self):
        db_variables = set(db_ids_by_model_variables())
        model_variables = set(gather_variable_declarations(self.model, 'db')) | set(gather_variable_declarations(self.model, 'separate_db'))

        self.assertGreaterEqual(len(db_variables), 5)
        self.assertEqual(db_variables - {all_dbs('').UPDATE_ALL_MISTER.db_id}, model_variables)

    def test_target_variables_are_declared_in_the_model(self):
        target_variables = gather_target_variables(self.model)
        declared_variables = set(gather_variable_declarations(self.model))

        self.assertGreaterEqual(len(target_variables), 5)
        self.assertEqual(target_variables, declared_variables)

    def test_target_formatters_are_declared_in_the_model(self):
        target_formatters = gather_target_formatters(self.model)
        declared_formatters = set(gather_formatter_declarations(self.model))

        intersection = target_formatters & declared_formatters

        self.assertGreaterEqual(len(intersection), 5)
        self.assertEqual(target_formatters, intersection)

    def test_declared_formatters_not_used_as_target_are_variables(self):
        target_formatters = gather_target_formatters(self.model)
        declared_formatters = set(gather_formatter_declarations(self.model))

        non_target_formatters = declared_formatters - target_formatters
        declared_variables = set(gather_variable_declarations(self.model))

        intersection = non_target_formatters & declared_variables

        self.assertGreaterEqual(len(intersection), 1)
        self.assertEqual(non_target_formatters, intersection)

    def test_navigate_targets_except_main_menus_are_items_or_special_navigate_targets(self):
        navigate_targets = gather_navigate_targets(self.model) | {
            'advisories',
            'news',
            'main_menu_login',
            'main_menu_account',
            'test_menu',
            'retroaccount_device_verification_result',
        }
        section_names = set(gather_section_names(self.model)) | set(special_navigate_targets())

        self.assertGreaterEqual(len(section_names), 1)
        self.assertEqual(navigate_targets, section_names)

    def test_retroaccount_link_fpga_id_entry___confirms_before_extracting_chip_id(self):
        entry = self._retroaccount_entry('# Link FPGA ID')
        action = entry['actions']['ok'][0]
        confirmation = action['false'][0]

        self.assertEqual('# Link FPGA ID', entry['title'])
        self.assertEqual('{retroaccount_device_verification_description}', entry['description'])
        self.assertEqual('condition', action['type'])
        self.assertEqual('retroaccount_device_verified', action['variable'])
        self.assertEqual('Link FPGA ID', confirmation['header'])
        self.assertEqual('confirm', confirmation['ui'])
        self.assertEqual('Back', confirmation['preselected_action'])
        self.assertIn('around 10 seconds', confirmation['text'][-1])
        self.assertEqual([
            {'type': 'extract_chip_id'},
            {'type': 'navigate', 'target': 'retroaccount_device_verification_status'},
        ], confirmation['actions'][0]['fixed'])

    def test_retroaccount_login_entry___opens_account_submenu_after_success(self):
        entry = next(entry for entry in self.model['items']['main_menu_login']['entries'] if entry.get('title') == '# Login')
        device_login = entry['actions']['ok'][0]
        main_menu_idle = self.model['items']['main_menu_account']['on_idle'][1]

        self.assertEqual('# Login', entry['title'])
        self.assertEqual('device_login', device_login['ui'])
        self.assertEqual([
            {'type': 'set_variable', 'target': 'retroaccount_open_account_after_login', 'value': 'true'},
            {'type': 'apply_theme'},
            {'type': 'navigate', 'target': 'main_menu_account'},
        ], device_login['success_effects'])
        self.assertEqual('retroaccount_open_account_after_login', main_menu_idle['variable'])
        self.assertEqual([
            {'type': 'set_variable', 'target': 'retroaccount_open_account_after_login', 'value': 'false'},
            {'type': 'navigate', 'target': 'retroaccount_account_menu'},
        ], main_menu_idle['true'])

    def test_retroaccount_account_entry___keeps_static_description(self):
        entry = next(entry for entry in self.model['items']['main_menu_account']['entries'] if entry.get('title') == '# Account')

        self.assertEqual('From RetroAccount. {retroaccount_checking}', entry['description'])


    def test_retroaccount_linked_fpga_id_entry___explains_that_fpga_id_is_linked(self):
        entry = self._retroaccount_entry('# Link FPGA ID')
        message = entry['actions']['ok'][0]['true'][0]

        self.assertEqual('message', message['ui'])
        self.assertEqual('FPGA ID Linked', message['header'])
        self.assertIn('FPGA ID is linked', message['text'][0])
        self.assertEqual('{retroaccount_verified_chip_id_message}', message['text'][1])

    def test_retroaccount_manage_account_entry___shows_device_label(self):
        entry = self._retroaccount_entry('# Manage Your Account')
        message = entry['actions']['ok'][0]

        self.assertEqual('# Manage Your Account', entry['title'])
        self.assertEqual('Manage Your Account', message['header'])
        self.assertEqual('{device_label:device_label_message}', message['text'][0])

    def test_exit_and_run___with_unsaved_changes___offers_save_or_ignore_as_menu_entries(self):
        for menu in ('main_menu_login', 'main_menu_account'):
            entry = self._entry(menu, 'EXIT and RUN UPDATE ALL')
            condition = entry['actions']['ok'][1]
            dialog = condition['true'][0]

            self.assertEqual('', entry['description'])
            self.assertEqual('needs_save', condition['variable'])
            self.assertEqual('menu', dialog['ui'])
            self.assertEqual('Unsaved Changes', dialog['header'])
            self.assertEqual([
                'SAVE AND RUN',
                'IGNORE CHANGES AND RUN',
            ], [option['title'] for option in dialog['entries']])
            self.assertEqual([
                {'type': 'save'},
                {'type': 'navigate', 'target': 'exit_and_run'},
            ], dialog['entries'][0]['actions']['ok'])
            self.assertEqual([
                {'type': 'prepare_exit_without_save'},
                {'type': 'navigate', 'target': 'exit_and_run'},
            ], dialog['entries'][1]['actions']['ok'])
            self.assertEqual([
                {'type': 'navigate', 'target': 'exit_and_run'},
            ], condition['false'])

    def _entry(self, menu, title):
        for entry in self.model['items'][menu]['entries']:
            if entry and entry.get('title') == title:
                return entry
        raise AssertionError(f'Entry "{title}" not found in menu "{menu}".')

    def _assert_uninstall_action(self, menu, title, variable, db_id, uninstall_title):
        entry = self._entry(menu, title)
        action = entry['actions'].get('uninstall')
        self.assertIsNotNone(action, f'{menu}: {title}')
        self.assertEqual({'type': 'any_database_installed', 'db_ids': [db_id]}, action['if'], f'{menu}: {title}')

        ui = action['chain'][0]['actions'][0]['fixed'][0]
        self.assertEqual('uninstall_db', ui['ui'], f'{menu}: {title}')
        self.assertEqual([db_id], ui['db_ids'], f'{menu}: {title}')
        self.assertEqual(uninstall_title, ui['title'], f'{menu}: {title}')
        self.assertEqual(
            {'type': 'set_variable', 'target': variable, 'value': 'false'},
            ui['on_success'][0],
            f'{menu}: {title}',
        )

    def test_mrext_entry___when_enabling_with_zaparoo_disabled___asks_to_enable_zaparoo(self):
        app = self._execute_tools_mrext_action('false', 'false')

        self.assertEqual('true', app.ui.get_value('mrext/all'))
        self.assertEqual('false', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual('confirm', app.last_confirm['ui'])
        self.assertEqual('Activate Zaparoo?', app.last_confirm['header'])
        self.assertEqual('Yes', app.last_confirm['preselected_action'])

    def test_mrext_zaparoo_confirmation_yes___enables_zaparoo_without_touching_the_frontend(self):
        app = self._execute_tools_mrext_action('false', 'false', confirm_action_title='Yes')

        self.assertEqual('true', app.ui.get_value('mrext/all'))
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual('false', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual(1, len(app.confirms))
        self.assertEqual([], app.mister_ini_effects)

    def test_mrext_entry___when_disabling_mrext___does_not_ask_to_enable_zaparoo(self):
        app = self._execute_tools_mrext_action('true', 'false')

        self.assertIsNone(app.last_confirm)
        self.assertEqual('false', app.ui.get_value('mrext/all'))
        self.assertEqual('false', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))

    def test_mrext_entry___when_zaparoo_is_already_enabled___does_not_ask_to_enable_zaparoo(self):
        app = self._execute_tools_mrext_action('false', 'true')

        self.assertIsNone(app.last_confirm)
        self.assertEqual('true', app.ui.get_value('mrext/all'))
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))

    def test_zaparoo_tools_entry___toggles_the_zaparoo_database_without_prompting(self):
        entry = self._entry('tools_and_scripts_menu', '# Zaparoo')
        self.assertEqual('{ZaparooProject/Zaparoo_MiSTer:enabled} NFC Launcher (Zaparoo Core)', entry['description'])
        self.assertIn('info', entry['actions'])

        app = self._execute_zaparoo_database_action('false', 'false')

        self.assertIsNone(app.last_confirm)
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual('false', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual([], app.mister_ini_effects)

    def test_zaparoo_tools_entry___when_disabling_with_frontend_on___switches_the_frontend_off(self):
        app = self._execute_zaparoo_database_action('true', 'true')

        self.assertEqual('false', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual('false', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual([zaparoo_frontend_del_effect()], app.mister_ini_effects)

    def test_zaparoo_tools_entry___when_disabling_with_frontend_off___only_disables_the_database(self):
        app = self._execute_zaparoo_database_action('true', 'false')

        self.assertEqual('false', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual([], app.mister_ini_effects)

    def test_retroachievements_other_cores_entry___is_second_and_uses_setup_effect(self):
        other_cores = self.model['items']['other_cores_menu']
        entry = other_cores['entries'][1]
        action = entry['actions']['ok']

        self.assertEqual('# RetroAchievements Cores', entry['title'])
        self.assertEqual('theypsilon/RetroAchievementsDB_MiSTer', list(other_cores['variables'])[1])
        self.assertEqual({'type': 'retroachievements_db_toggle'}, action[0])
        self.assertEqual('mister_ini_add', action[1]['type'])
        self.assertEqual('theypsilon/RetroAchievementsDB_MiSTer', action[1]['variable'])
        self.assertEqual({'RA_*': {'main': 'MiSTer_RA'}}, action[1]['target'])
        self.assertEqual('condition', action[2]['type'])
        self.assertEqual('retroachievements_cfg_status', action[2]['variable'])
        self.assertEqual([], action[2]['ok'])
        self.assertEqual('RetroAchievements Setup', action[2]['installed'][0]['header'])
        self.assertEqual('RetroAchievements Setup', action[2]['missing_credentials'][0]['header'])
        self.assertEqual(action, entry['actions']['toggle'])

    def test_core_menus___have_select_info_back_buttons(self):
        for menu_id in ('other_cores_menu', 'hybrid_cores_menu', 'jtcores_menu', 'coin_op_collection_menu'):
            with self.subTest(menu_id=menu_id):
                menu = dict(self.model['items'][menu_id])
                expand_type(menu, self.model['base_types'])

                self.assertEqual('ui', menu['type'])
                self.assertEqual([
                    {'title': 'Select', 'type': 'symbol', 'symbol': 'ok'},
                    {'title': 'Info', 'type': 'symbol', 'symbol': 'info'},
                    {'title': 'Back', 'type': 'fixed', 'fixed': [{'type': 'navigate', 'target': 'back'}]},
                ], menu['actions'])

    def test_other_cores_menu___has_hybrid_cores_submenu_at_bottom(self):
        entry = self.model['items']['other_cores_menu']['entries'][-1]

        self.assertEqual('# Hybrid Cores', entry['title'])
        self.assertEqual('Hybrid FPGA/ARM cores and ports', entry['description'])
        self.assertEqual([{
            'ui': 'message',
            'header': 'About Hybrid Cores',
            'text': [
                "Hybrid cores combine FPGA logic with software running on MiSTer's ARM processor.",
                ' ',
                'Unlike traditional MiSTer cores, they do not recreate the complete system in FPGA hardware.',
                'The FPGA is therefore not fully taken advantage of when using these cores.',
            ],
            'effects': [{'type': 'navigate', 'target': 'hybrid_cores_menu'}],
        }], entry['actions']['ok'])

    def test_other_cores_db_entries___have_conditional_uninstall_action(self):
        expected = {
            '# RetroAchievements Cores': ('theypsilon/RetroAchievementsDB_MiSTer', 'theypsilon/RetroAchievementsDB_MiSTer'),
            '# Physical CD Support': ('MultiDatabases/physical-disc', 'MultiDatabases/physical-disc'),
            '# Unofficial Distribution': ('unofficial_updater', 'theypsilon_unofficial_distribution'),
            '# Arcade Offset': ('arcade_offset_downloader', 'arcade_offset_folder'),
            '# LLAPI Forks Folder': ('llapi_updater', 'llapi_folder'),
            '# Y/C Builds': ('MikeS11/YC_Builds-MiSTer', 'MikeS11/YC_Builds-MiSTer'),
            '# Paprium MegaDrive': ('MultiDatabases/paprium', 'MultiDatabases/paprium'),
            '# MMS2 GB Core': ('MultiDatabases/mms2-gb', 'MultiDatabases/mms2-gb'),
            '# Alt Cores': ('ajgowans/alt-cores', 'ajgowans/alt-cores'),
            '# Dual RAM Console Cores': ('TheJesusFish/Dual-Ram-Console-Cores', 'TheJesusFish/Dual-Ram-Console-Cores'),
            '# MiSTer Frontier': ('MiSTerOrganize/MiSTer_Frontier', 'MiSTerOrganize/MiSTer_Frontier'),
            '# Maldita Castilla MiSTer': ('MultiDatabases/maldita-castilla', 'MultiDatabases/maldita-castilla'),
            '# DreamSTer': ('MultiDatabases/dreamster', 'MultiDatabases/dreamster'),
            '# NDS4MiSTer': ('nds4mister', 'nds4mister'),
            '# Sonic Mania MiSTer': ('MultiDatabases/sonic-mania', 'MultiDatabases/sonic-mania'),
            '# MiSTer Duke3D': ('MultiDatabases/duke3d', 'MultiDatabases/duke3d'),
            '# MiSTer Quake': ('MultiDatabases/mister-quake', 'MultiDatabases/mister-quake'),
            '# Diablo MiSTer': ('MultiDatabases/diablo', 'MultiDatabases/diablo'),
            '# NBlood MiSTer': ('MultiDatabases/nblood', 'MultiDatabases/nblood'),
            '# MegaVGMDrive': ('MultiDatabases/megavgmdrive', 'MultiDatabases/megavgmdrive'),
        }

        # Entries that write to MiSTer.ini on install must undo those edits on uninstall.
        ini_del_targets = {
            '# RetroAchievements Cores': {'RA_*': {'main': 'MiSTer_RA'}},
            '# Physical CD Support': {'A0CD-*': {'main': 'MiSTer_Physical-CD'}},
            '# Maldita Castilla MiSTer': {
                'Maldita Castilla': {'main': None},
            },
            '# Sonic Mania MiSTer': {
                'Sonic Mania': {'main': 'MiSTer_SonicMania'},
                'Sonic Mania (4:3)': {'main': 'MiSTer_SonicMania'},
            },
            '# MiSTer Duke3D': {
                'DUKE3D': {'main': 'Mister_duke3d', 'vga_scaler': '0'},
                'Mister_duke3d': {'main': 'Mister_duke3d', 'vga_scaler': '0'},
            },
            '# MiSTer Quake': {
                'Quake': {'main': 'MiSTer_Quake', 'vga_scaler': '0'},
                'MiSTer_Quake': {'main': 'MiSTer_Quake', 'vga_scaler': '0'},
            },
            '# NBlood MiSTer': {
                'NBlood': {'main': 'Mister_NBlood'},
                'Mister_NBlood': {'main': 'Mister_NBlood'},
            },
        }

        for title, (variable, db_id) in expected.items():
            entry = self._entry(self._core_menu(title), title)
            action = entry['actions'].get('uninstall')
            self.assertIsNotNone(action, title)
            self.assertEqual({'type': 'any_database_installed', 'db_ids': [db_id]}, action['if'], title)

            confirm = action['chain'][0]
            self.assertEqual('confirm', confirm['ui'], title)
            self.assertEqual('No', confirm['preselected_action'], title)

            yes, no = confirm['actions']
            ui = yes['fixed'][0]
            self.assertEqual('uninstall_db', ui['ui'], title)
            self.assertEqual([db_id], ui['db_ids'], title)
            self.assertEqual(title.lstrip('# '), ui['title'], title)

            expected_on_success = [
                {'type': 'set_variable', 'target': variable, 'value': 'false'},
            ]
            if title in ini_del_targets:
                expected_on_success.append(
                    {'type': 'mister_ini_del', 'immediate': True, 'variable': variable, 'target': ini_del_targets[title]},
                )
            expected_on_success.append({'type': 'navigate', 'target': 'back'})

            self.assertEqual(expected_on_success, ui['on_success'], title)
            self.assertEqual([{'type': 'navigate', 'target': 'back'}], no['fixed'], title)

    def test_primary_tools_and_extra_content_db_entries___have_explicit_uninstall_actions(self):
        expected = [
            ('jtcores_menu', '# JTCORES Enabled', 'jotego_updater', 'jtcores', 'JTCORES for MiSTer'),
            ('coin_op_collection_menu', '# Coin-Op', 'coin_op_collection_downloader',
             'Coin-OpCollection/Distribution-MiSTerFPGA', 'Coin-Op Collection'),
            ('names_txt_menu', '# Arcade Names TXT', 'arcade_names_txt', 'arcade_names_txt', 'Arcade Names TXT'),
            ('tools_and_scripts_menu', '# MiSTer Extensions (wizzo)', 'mrext/all', 'mrext/all',
             'MiSTer Extensions'),
            ('tools_and_scripts_menu', '# MiSTer Super Attract Mode', 'mistersam_files_downloader',
             'MiSTer_SAM_files', 'MiSTer Super Attract Mode'),
            ('tools_and_scripts_menu', '# 240p Test Suites', 'ajgowans/240p',
             'ajgowans/240p', '240p Test Suites'),
            ('tools_and_scripts_menu', '# Anime0t4ku MiSTer Scripts', 'anime0t4ku_mister_scripts',
             'anime0t4ku_mister_scripts', 'Anime0t4ku MiSTer Scripts'),
            ('tools_and_scripts_menu', '# CIFS Scripts', 'MultiDatabases/cifs-scripts',
             'MultiDatabases/cifs-scripts', 'CIFS Scripts'),
            ('tools_and_scripts_menu', '# MiSTer Hi-Fi', 'MultiDatabases/mister-hifi',
             'MultiDatabases/mister-hifi', 'MiSTer Hi-Fi'),
            ('tools_and_scripts_menu', '# MiSTerFin', 'MultiDatabases/misterfin',
             'MultiDatabases/misterfin', 'MiSTerFin'),
            ('tools_and_scripts_menu', '# MiSTer DVD', 'MultiDatabases/mister-dvd',
             'MultiDatabases/mister-dvd', 'MiSTer DVD'),
            ('tools_and_scripts_menu', '# Disc Tools', 'MultiDatabases/disc-tools',
             'MultiDatabases/disc-tools', 'Disc Tools'),
            ('tools_and_scripts_menu', '# Shmup Deck', 'MultiDatabases/shmup-deck',
             'MultiDatabases/shmup-deck', 'Shmup Deck'),
            ('tools_and_scripts_menu', '# MiSTer Monitor', 'chipster6502/MiSTer_monitor_DB',
             'chipster6502/MiSTer_monitor_DB', 'MiSTer Monitor'),
            ('tools_and_scripts_menu', '# tty2oled Add-on script', 'tty2oled_files_downloader',
             'tty2oled_files', 'tty2oled Add-on script'),
            ('tools_and_scripts_menu', '# i2c2oled Add-on script', 'i2c2oled_files_downloader',
             'i2c2oled_files', 'i2c2oled Add-on script'),
            ('tools_and_scripts_menu', '# RetroSpy utility', 'retrospy/retrospy-MiSTer',
             'retrospy/retrospy-MiSTer', 'RetroSpy utility'),
            ('tools_and_scripts_menu', '# Zaparoo', 'ZaparooProject/Zaparoo_MiSTer',
             'ZaparooProject/Zaparoo_MiSTer', 'Zaparoo'),
            ('frontends_menu', '# Degauss', 'degauss', 'degauss', 'Degauss'),
            ('extra_content_menu', '# Uberyoji Boot ROMs', 'uberyoji_mister_boot_roms_mgl',
             'uberyoji_mister_boot_roms_mgl', 'Uberyoji Boot ROMs'),
            ('rannysnice_wallpapers_menu', '# Wallpapers Enabled', 'Ranny-Snice/Ranny-Snice-Wallpapers',
             'Ranny-Snice/Ranny-Snice-Wallpapers', 'Ranny Snice Wallpapers'),
            ('anime0t4ku_wallpapers_menu', '# Unrestricted Anime0t4ku 16:9 Wallpapers',
             'anime0t4ku_wallpapers', 'anime0t4ku_wallpapers', 'Unrestricted Anime0t4ku Wallpapers'),
            ('anime0t4ku_wallpapers_menu', '# PCN Challenge 16:9 Wallpapers',
             'pcn_challenge_wallpapers', 'pcn_challenge_wallpapers', 'PCN Challenge Wallpapers'),
        ]

        for args in expected:
            self._assert_uninstall_action(*args)

    def test_distribution_and_names_txt_entries___do_not_offer_uninstall(self):
        excluded = [
            ('main_menu_login', '# Main Distribution'),
            ('main_menu_account', '# Main Distribution'),
            ('main_distribution_menu', '# Distribution Enabled'),
            ('tools_and_scripts_menu', '# Names TXT'),
            ('names_txt_menu', '# Names TXT'),
        ]

        for menu, title in excluded:
            self.assertNotIn('uninstall', self._entry(menu, title)['actions'], f'{menu}: {title}')

    def test_manuals_select_all_entry___has_uninstall_all_for_every_manual_database(self):
        manual_db_ids = list(gather_variable_declarations(self.model, 'manuals'))
        entry = self.model['items']['game_manuals_en_db_menu']['entries'][0]
        action = entry['actions']['uninstall_all']

        self.assertEqual({'type': 'any_database_installed', 'db_ids': manual_db_ids}, action['if'])
        ui = action['chain'][0]['actions'][0]['fixed'][0]
        self.assertEqual(manual_db_ids, ui['db_ids'])
        self.assertEqual('All Manuals Databases', ui['title'])
        self.assertEqual(
            {'type': 'select_all_ajgowans_manuals_dbs', 'action': 'unapply'},
            ui['on_success'][-2],
        )

    def test_settings_screen_model___is_plain_data_that_serializes_to_json(self):
        json.dumps(settings_screen_model())

    def test_arcade_organizer_topdir_formatter___labels_every_declared_value(self):
        menu = self.model['items']['arcade_organizer_menu']

        self.assertEqual(
            menu['variables']['arcade_organizer_topdir']['values'],
            list(menu['formatters']['capitalize']),
        )

    def test_game_artwork_entry___is_immediately_above_game_manuals(self):
        titles = [entry.get('title') for entry in self.model['items']['extra_content_menu']['entries']]

        artwork_index = titles.index('# Game Artwork DBs')

        self.assertEqual('# Game Manuals (EN) DBs', titles[artwork_index + 1])
        self.assertEqual(
            [{'type': 'navigate', 'target': 'game_artwork_db_menu'}],
            self._entry('extra_content_menu', '# Game Artwork DBs')['actions']['ok'],
        )

    def test_game_artwork_entry___info_explains_the_curated_scraping_free_images(self):
        extra_content_menu = dict(self.model['items']['extra_content_menu'])
        expand_type(extra_content_menu, self.model['base_types'])
        info = self._entry('extra_content_menu', '# Game Artwork DBs')['actions']['info'][0]

        self.assertEqual('ui', extra_content_menu['type'])
        self.assertEqual(
            ['Select', 'Toggle', 'Info', 'Back'],
            [action['title'] for action in extra_content_menu['actions']],
        )
        self.assertEqual('message', info['ui'])
        self.assertEqual('About Game Artwork DBs', info['header'])
        text = ' '.join(info['text'])
        self.assertIn('box art, screenshots and title screens', text)
        self.assertIn('MiSTer Monitor and compatible frontends', text)
        self.assertIn('avoid the need to scrape artwork', text)
        self.assertIn('The collection is curated and optimized for MiSTer.', text)
        self.assertIn('Maintainer: chipster6502', text)

    def test_game_manuals_entry___info_explains_how_to_open_installed_manuals(self):
        info = self._entry('extra_content_menu', '# Game Manuals (EN) DBs')['actions']['info'][0]

        self.assertEqual('message', info['ui'])
        self.assertEqual('About Game Manuals (EN) DBs', info['header'])
        text = ' '.join(info['text'])
        self.assertIn('English-language game manuals', text)
        self.assertIn('open the in-game OSD to view its installed manual', text)
        self.assertIn('Maintainer: Moondandy', text)

    def test_uberyoji_boot_roms_entry___info_explains_mgl_launchers_are_not_bios_replacements(self):
        info = self._entry('extra_content_menu', '# Uberyoji Boot ROMs')['actions']['info'][0]

        self.assertEqual('message', info['ui'])
        self.assertEqual('Uberyoji Boot ROMs', info['header'])
        text = ' '.join(info['text'])
        self.assertIn('custom boot ROMs', text)
        self.assertIn("MiSTer's _Console (autoboot) folder", text)
        self.assertIn('MGL launchers', text)
        self.assertIn('not BIOS replacements', text)
        self.assertIn('Maintainer: uberyoji', text)

    def test_artwork_and_manuals_entries___describe_the_content_instead_of_repeating_the_maintainer(self):
        artwork = self._entry('extra_content_menu', '# Game Artwork DBs')
        manuals = self._entry('extra_content_menu', '# Game Manuals (EN) DBs')

        self.assertEqual(
            '{chipster6502_artwork_kinds_general_selector:multi_db_status}Box Art, Screenshots & Title Screens',
            artwork['description'],
        )
        self.assertEqual(
            '{ajgowans_manuals_dbs_general_selector:multi_db_status}In-Game PDFs',
            manuals['description'],
        )
        self.assertEqual(
            {'false': '', 'true': 'All On. '},
            self.model['items']['extra_content_menu']['formatters']['multi_db_status'],
        )

    def test_artwork_catalog___contains_documented_image_counts(self):
        self.assertEqual(39, len(_ARTWORK_DATABASES))
        self.assertEqual(23658, sum(boxes for _db_id, _title, boxes, _screenshots, _titles in _ARTWORK_DATABASES))
        self.assertEqual(22662, sum(screenshots for _db_id, _title, _boxes, screenshots, _titles in _ARTWORK_DATABASES))
        self.assertEqual(23204, sum(titles for _db_id, _title, _boxes, _screenshots, titles in _ARTWORK_DATABASES))

    def test_artwork_catalog___lists_every_box_art_database(self):
        self.assertEqual(
            [db.db_id for db in chipster6502_artwork_box_dbs()],
            [db_id for db_id, *_rest in _ARTWORK_DATABASES],
        )

    def test_artwork_variables___declare_box_art_and_each_pack_in_their_own_group(self):
        self.assertEqual(
            {db.db_id for db in chipster6502_artwork_box_dbs()},
            set(gather_variable_declarations(self.model, 'artwork')),
        )
        separate_db_variables = set(gather_variable_declarations(self.model, 'separate_db'))
        for pack in ('screenshots', 'titles'):
            pack_variables = set(gather_variable_declarations(self.model, f'artwork_{pack}'))
            self.assertEqual({db.db_id for db in chipster6502_artwork_pack_dbs(pack)}, pack_variables)
            self.assertLessEqual(pack_variables, separate_db_variables)

    def test_game_artwork_db_menu___leads_to_box_art_screenshots_and_title_screens_with_their_selection(self):
        menu = self.model['items']['game_artwork_db_menu']

        self.assertEqual('Game Artwork DBs', menu['header'])
        self.assertEqual(
            [
                ('# Box Art', '{chipster6502_artwork_selected_style:artwork_box_art_summary}{chipster6502_artwork_selected_count} selected', 'game_artwork_box_art_db_menu'),
                ('# Screenshots', '{chipster6502_artwork_screenshots_selected_count} selected', 'game_artwork_screenshots_db_menu'),
                ('# Title Screens', '{chipster6502_artwork_titles_selected_count} selected', 'game_artwork_titles_db_menu'),
            ],
            [
                (entry['title'], entry['description'], entry['actions']['ok'][0]['target'])
                for entry in menu['entries'][2:]
            ],
        )
        self.assertEqual('2D Boxes | ', menu['formatters']['artwork_box_art_summary']['box2d'])
        self.assertEqual('', menu['formatters']['artwork_box_art_summary']['none'])

    def test_game_artwork_db_menu___starts_with_select_all_for_every_kind(self):
        select_all, separator, *_kinds = self.model['items']['game_artwork_db_menu']['entries']

        self.assertEqual(' {chipster6502_artwork_kinds_general_selector:artwork_kinds_selector_title}', select_all['title'])
        self.assertEqual(
            '{chipster6502_artwork_kinds_general_selector:select_all_artwork_kinds_toggle}69524 images | 9.73GB total',
            select_all['description'],
        )
        self.assertEqual({}, separator)

    def test_game_artwork_select_all___checks_free_space_against_every_kind_installed_with_128kb_clusters(self):
        condition = self.model['items']['game_artwork_db_menu']['entries'][0]['actions']['ok'][0]
        compare, space_condition = condition['false']
        toggle = {'type': 'select_all_chipster6502_artwork_kinds', 'action': 'toggle'}

        self.assertEqual('chipster6502_artwork_kinds_general_selector', condition['variable'])
        self.assertEqual([toggle], condition['true'])
        self.assertEqual(3_238_002_688 + 3_565_682_688 + 3_639_738_368, compare['left'])
        self.assertEqual('media_fat_available_space', compare['right'])
        confirm = space_condition['right'][0]
        self.assertEqual('Enable All Game Artwork DBs?', confirm['header'])
        self.assertIn('69,524 images taking up to 9.73 GB', ' '.join(confirm['text']))
        self.assertEqual(toggle, confirm['actions'][0]['fixed'][0])
        self.assertEqual('Not Enough Free Space!', space_condition['left'][0]['header'])
        self.assertEqual('Not Enough Free Space!', space_condition['equal'][0]['header'])

    def test_artwork_and_manuals_sizes___say_up_to_only_in_confirmation_screens(self):
        size = re.compile(r'\d[\d.]*\s?[MG]B\b')
        menus = ('game_artwork_db_menu', 'game_artwork_box_art_db_menu', 'game_artwork_screenshots_db_menu',
                 'game_artwork_titles_db_menu', 'game_manuals_en_db_menu')
        confirm_lines, descriptions = [], []

        def collect(node):
            if isinstance(node, dict):
                if node.get('ui') == 'confirm':
                    confirm_lines.extend(node.get('text', []))
                if isinstance(node.get('description'), str):
                    descriptions.append(node['description'])
                for value in node.values():
                    collect(value)
            elif isinstance(node, list):
                for value in node:
                    collect(value)

        for menu in menus:
            collect(self.model['items'][menu])
        sized_confirm_lines = [line for line in confirm_lines if size.search(line)]
        sized_descriptions = [line for line in descriptions if size.search(line)]

        self.assertGreater(len(sized_confirm_lines), 10)
        self.assertGreater(len(sized_descriptions), 10)
        for line in sized_confirm_lines:
            self.assertRegex(line, r'up to \d[\d.]*\s?[MG]B', line)
        for line in sized_descriptions:
            self.assertNotIn('up to', line)

    def test_artwork_sizes___are_shown_rounded_up_in_gb_of_1024_cubed_bytes(self):
        self.assertEqual(
            [
                '{chipster6502_artwork_kinds_general_selector:select_all_artwork_kinds_toggle}69524 images | 9.73GB total',
                '{chipster6502_artwork_dbs_general_selector:select_all_artwork_toggle}23658 images | 3.02GB total',
                '{chipster6502_artwork_screenshots_dbs_general_selector:select_all_artwork_pack_toggle}22662 images | 3.33GB total',
                '{chipster6502_artwork_titles_dbs_general_selector:select_all_artwork_pack_toggle}23204 images | 3.39GB total',
            ],
            [
                self.model['items'][menu]['entries'][0]['description']
                for menu in ('game_artwork_db_menu', 'game_artwork_box_art_db_menu',
                             'game_artwork_screenshots_db_menu', 'game_artwork_titles_db_menu')
            ],
        )

    def test_artwork_pack_menus___offer_select_all_then_every_system(self):
        for pack, header in (('screenshots', 'Screenshots'), ('titles', 'Title Screens')):
            with self.subTest(pack=pack):
                menu = self.model['items'][f'game_artwork_{pack}_db_menu']
                selector = f'chipster6502_artwork_{pack}_dbs_general_selector'
                select_all, separator, *systems = menu['entries']

                self.assertEqual(header, menu['header'])
                self.assertEqual(f' {{{selector}:artwork_pack_selector_title}}', select_all['title'])
                self.assertEqual({'false': 'Select All', 'true': 'Select None'}, menu['formatters']['artwork_pack_selector_title'])
                self.assertEqual(selector, select_all['actions']['ok'][0]['variable'])
                self.assertEqual({}, separator)
                self.assertEqual(
                    [f'# {title}' for _db_id, title, *_images in _ARTWORK_DATABASES],
                    [entry['title'] for entry in systems],
                )

    def test_artwork_submenus___say_what_they_install_then_where(self):
        self.assertEqual(
            {
                'game_artwork_box_art_db_menu': [
                    'Box images of each game, in the style you choose for each system.',
                    'Installed in docs/<SYSTEM>/Artwork/.',
                ],
                'game_artwork_screenshots_db_menu': [
                    'In-game screenshots of each game.',
                    'Installed in docs/<SYSTEM>/Screenshots/.',
                ],
                'game_artwork_titles_db_menu': [
                    'Title screen images of each game.',
                    'Installed in docs/<SYSTEM>/Titles/.',
                ],
            },
            {
                menu: self.model['items'][menu]['text']
                for menu in ('game_artwork_box_art_db_menu', 'game_artwork_screenshots_db_menu', 'game_artwork_titles_db_menu')
            },
        )

    def test_game_manuals_menu___says_what_it_installs_then_where(self):
        self.assertEqual(
            ['English-language game manuals, as PDF files.', 'Installed in docs/<SYSTEM>/.'],
            self.model['items']['game_manuals_en_db_menu']['text'],
        )

    def test_artwork_pack_database_entries___toggle_the_pack_database_and_unapply_its_select_all(self):
        entry = self._entry('game_artwork_screenshots_db_menu', '# NES')
        expected = [
            {'type': 'rotate_variable', 'target': 'chipster6502/artworkdb-nes-screenshots'},
            {'type': 'select_all_chipster6502_artwork_pack_dbs', 'pack': 'screenshots', 'action': 'unapply'},
        ]

        self.assertEqual('{chipster6502/artworkdb-nes-screenshots:enabled} 1421 images', entry['description'])
        self.assertEqual(expected, entry['actions']['ok'])
        self.assertEqual(expected, entry['actions']['toggle'])

    def test_artwork_pack_select_all___checks_free_space_against_the_installed_size_with_128kb_clusters(self):
        for pack, installed_bytes, images in (('screenshots', 3_565_682_688, '22,662'), ('titles', 3_639_738_368, '23,204')):
            with self.subTest(pack=pack):
                select_all = self.model['items'][f'game_artwork_{pack}_db_menu']['entries'][0]
                condition = select_all['actions']['ok'][0]
                compare, space_condition = condition['false']

                self.assertEqual(
                    [{'type': 'select_all_chipster6502_artwork_pack_dbs', 'pack': pack, 'action': 'toggle'}],
                    condition['true'],
                )
                self.assertEqual(installed_bytes, compare['left'])
                self.assertEqual('media_fat_available_space', compare['right'])
                confirm = space_condition['right'][0]
                self.assertIn(f'{images} images', ' '.join(confirm['text']))
                self.assertEqual(
                    {'type': 'select_all_chipster6502_artwork_pack_dbs', 'pack': pack, 'action': 'toggle'},
                    confirm['actions'][0]['fixed'][0],
                )
                self.assertEqual('Not Enough Free Space!', space_condition['left'][0]['header'])
                self.assertEqual('Not Enough Free Space!', space_condition['equal'][0]['header'])

    def test_artwork_pack_select_all_entries___have_uninstall_all_for_every_pack_database(self):
        for pack, title in (('screenshots', 'Screenshots'), ('titles', 'Title Screens')):
            with self.subTest(pack=pack):
                action = self.model['items'][f'game_artwork_{pack}_db_menu']['entries'][0]['actions']['uninstall_all']

                pack_db_ids = [db.db_id for db in chipster6502_artwork_pack_dbs(pack)]
                self.assertEqual({'type': 'any_database_installed', 'db_ids': pack_db_ids}, action['if'])
                ui = action['chain'][0]['actions'][0]['fixed'][0]
                self.assertEqual(pack_db_ids, ui['db_ids'])
                self.assertEqual(f'All {title} Databases', ui['title'])
                self.assertEqual(
                    {'type': 'select_all_chipster6502_artwork_pack_dbs', 'pack': pack, 'action': 'unapply'},
                    ui['on_success'][-2],
                )

    def test_each_artwork_pack_database_entry___has_its_own_uninstall_action(self):
        for pack, title in (('screenshots', 'Screenshots'), ('titles', 'Title Screens')):
            with self.subTest(pack=pack):
                menu = f'game_artwork_{pack}_db_menu'
                for db_id, system, *_images in _ARTWORK_DATABASES:
                    variable = f'{db_id}-{pack}'
                    self._assert_uninstall_action(menu, f'# {system}', variable, variable, f'{system} {title}')

    def test_artwork_styles___offer_only_published_identifiers_and_keep_friendly_formatter_labels(self):
        menu = self.model['items']['game_artwork_box_art_db_menu']
        style_variables = gather_variable_declarations(self.model, 'artwork_style')

        self.assertEqual(39, len(style_variables))
        for description in style_variables.values():
            self.assertEqual('box2d', description['default'])
            self.assertEqual(['box2d', 'box3d', 'mixrbv2'], description['values'])
        self.assertEqual(
            {'box2d': '2D Boxes', 'box3d': '3D Boxes', 'mixrbv2': 'Box + Screenshot'},
            menu['formatters']['artwork_style'],
        )

    def test_artwork_database_entries___toggle_enablement_and_select_opens_individual_style_picker(self):
        entry = self._entry('game_artwork_box_art_db_menu', '# NES')

        self.assertEqual(
            [
                {'type': 'rotate_variable', 'target': 'chipster6502/artworkdb-nes'},
                {'type': 'select_all_chipster6502_artwork_dbs', 'action': 'unapply'},
            ],
            entry['actions']['toggle'],
        )
        picker = entry['actions']['ok'][0]
        self.assertEqual('NES Artwork Style', picker['header'])
        enabled_entry = picker['entries'][0]
        self.assertEqual('# Enabled', enabled_entry['title'])
        self.assertEqual(
            [
                {'type': 'rotate_variable', 'target': 'chipster6502/artworkdb-nes'},
                {'type': 'select_all_chipster6502_artwork_dbs', 'action': 'unapply'},
            ],
            enabled_entry['actions']['ok'],
        )
        choices = [choice for choice in picker['entries'] if choice and choice['title'] != '# Enabled']
        self.assertEqual(
            ['# 2D Boxes', '# 3D Boxes', '# Box + Screenshot'],
            [choice['title'] for choice in choices],
        )
        self.assertEqual(
            'chipster6502/artworkdb-nes_style',
            choices[1]['actions']['ok'][0]['target'],
        )
        self.assertEqual('box3d', choices[1]['actions']['ok'][0]['style'])
        self.assertEqual('mixrbv2', choices[2]['actions']['ok'][0]['style'])

    def test_artwork_bulk_style_entry___offers_all_identifiers_for_enabled_databases(self):
        entry = self._entry('game_artwork_box_art_db_menu', '# Style for Selected DBs')
        picker = entry['actions']['ok'][0]

        self.assertEqual(
            ['# 2D Boxes', '# 3D Boxes', '# Box + Screenshot'],
            [choice['title'] for choice in picker['entries']],
        )
        effects = [
            choice['actions']['ok'][0]['true'][0]['actions'][0]['fixed'][0]
            for choice in picker['entries']
        ]
        self.assertEqual(['box2d', 'box3d', 'mixrbv2'], [effect['style'] for effect in effects])
        self.assertTrue(all(effect['type'] == 'apply_chipster6502_artwork_style_to_selected' for effect in effects))

    def test_artwork_select_all_entry___has_uninstall_all_for_every_artwork_database(self):
        artwork_db_ids = list(gather_variable_declarations(self.model, 'artwork'))
        entry = self.model['items']['game_artwork_box_art_db_menu']['entries'][0]
        action = entry['actions']['uninstall_all']

        self.assertEqual({'type': 'any_database_installed', 'db_ids': artwork_db_ids}, action['if'])
        ui = action['chain'][0]['actions'][0]['fixed'][0]
        self.assertEqual(artwork_db_ids, ui['db_ids'])
        self.assertEqual('All Artwork Databases', ui['title'])
        self.assertEqual(
            {'type': 'select_all_chipster6502_artwork_dbs', 'action': 'unapply'},
            ui['on_success'][-2],
        )

    def test_each_artwork_database_entry___has_its_own_uninstall_action(self):
        artwork_variables = gather_variable_declarations(self.model, 'artwork')
        entries = self.model['items']['game_artwork_box_art_db_menu']['entries']
        matched_variables = set()

        for entry in entries:
            if not entry:
                continue

            variables = [
                variable for variable in artwork_variables
                if f'{{{variable}:' in entry.get('description', '')
            ]
            if not variables:
                continue

            self.assertEqual(1, len(variables), entry['title'])
            variable = variables[0]
            matched_variables.add(variable)
            self._assert_uninstall_action(
                'game_artwork_box_art_db_menu',
                entry['title'],
                variable,
                variable,
                f"{entry['title'].lstrip('# ')} Artwork",
            )

            ui = entry['actions']['uninstall']['chain'][0]['actions'][0]['fixed'][0]
            self.assertIn(
                {'type': 'select_all_chipster6502_artwork_dbs', 'action': 'unapply'},
                ui['on_success'],
                entry['title'],
            )

        self.assertEqual(set(artwork_variables), matched_variables)

    def test_each_manual_database_entry___has_its_own_uninstall_action(self):
        manual_variables = gather_variable_declarations(self.model, 'manuals')
        entries = self.model['items']['game_manuals_en_db_menu']['entries']
        matched_variables = set()

        for entry in entries:
            if not entry:
                continue

            variables = [
                variable for variable in manual_variables
                if f'{{{variable}:' in entry.get('description', '')
            ]
            if not variables:
                continue

            self.assertEqual(1, len(variables), entry['title'])
            variable = variables[0]
            matched_variables.add(variable)
            self._assert_uninstall_action(
                'game_manuals_en_db_menu',
                entry['title'],
                variable,
                variable,
                f"{entry['title'].lstrip('# ')} Manuals",
            )

            ui = entry['actions']['uninstall']['chain'][0]['actions'][0]['fixed'][0]
            self.assertIn(
                {'type': 'select_all_ajgowans_manuals_dbs', 'action': 'unapply'},
                ui['on_success'],
                entry['title'],
            )

        self.assertEqual(set(manual_variables), matched_variables)

    def test_entries_that_lead_to_a_menu___do_not_offer_uninstall(self):
        submenu_targets = set(self.model['items'])
        for menu, item in self.model['items'].items():
            for entry in item.get('entries', []):
                if not entry:
                    continue
                targets = _navigate_targets(entry.get('actions', {}).get('ok', []))
                if targets & submenu_targets:
                    # MiSTer Monitor and Degauss are installable databases whose enable
                    # flow optionally leads to artwork selection; they are not submenu launchers.
                    if (menu, entry.get('title')) in (
                            ('tools_and_scripts_menu', '# MiSTer Monitor'),
                            ('frontends_menu', '# Degauss'),
                    ):
                        self.assertEqual({'game_artwork_db_menu'}, targets & submenu_targets)
                        continue
                    self.assertNotIn(
                        'uninstall',
                        entry['actions'],
                        f"{menu}: {entry.get('title')} -> {sorted(targets & submenu_targets)}",
                    )

    def test_zaparoo_database_toggle_uninstall___disables_frontend_and_immediately_removes_its_ini_sections(self):
        self._assert_frontend_uninstall('tools_and_scripts_menu', '# Zaparoo',
                                        'ZaparooProject/Zaparoo_MiSTer', zaparoo_frontend_del_effect())

    def test_uninstall_db_action___with_on_success_effects___inserts_them_right_before_navigate_back(self):
        extra = [{'type': 'set_variable', 'target': 'some_flag', 'value': 'true'}]

        action = uninstall_db_action('some_var', 'some/db', 'Some DB', on_success=lambda then: [*extra, *then])

        ui = action['chain'][0]['actions'][0]['fixed'][0]
        self.assertEqual([
            {'type': 'set_variable', 'target': 'some_var', 'value': 'false'},
            {'type': 'set_variable', 'target': 'some_flag', 'value': 'true'},
            {'type': 'navigate', 'target': 'back'},
        ], ui['on_success'])

    def test_uninstall_db_action___without_on_success_effects___only_resets_variables_then_navigates_back(self):
        action = uninstall_db_action('some_var', 'some/db', 'Some DB')

        ui = action['chain'][0]['actions'][0]['fixed'][0]
        self.assertEqual([
            {'type': 'set_variable', 'target': 'some_var', 'value': 'false'},
            {'type': 'navigate', 'target': 'back'},
        ], ui['on_success'])

    def test_uninstall_db_action___holds_while_its_database_is_installed(self):
        action = uninstall_db_action('some_var', 'some/db', 'Some DB')

        self.assertEqual({'type': 'any_database_installed', 'db_ids': ['some/db']}, action['if'])

    def test_uninstall_db_action_for_id___uses_db_id_as_the_variable(self):
        extra = [{'type': 'set_variable', 'target': 'some_flag', 'value': 'true'}]

        self.assertEqual(
            uninstall_db_action('some/db', 'some/db', 'Some DB', on_success=lambda then: [*extra, *then]),
            uninstall_db_action_for_id('some/db', 'Some DB', on_success=lambda then: [*extra, *then]),
        )

    def test_uninstall_db_action_manuals___holds_while_any_of_its_databases_is_installed_and_resets_each_of_them(self):
        db_ids = ['manuals/one', 'manuals/two']
        extra = [{'type': 'set_variable', 'target': 'some_flag', 'value': 'true'}]

        action = uninstall_db_action_manuals(db_ids, 'Game Manuals', on_success=lambda then: [*extra, *then])

        self.assertEqual({'type': 'any_database_installed', 'db_ids': db_ids}, action['if'])
        confirm = action['chain'][0]
        self.assertEqual([
            'This will uninstall 2 manuals databases.',
            ' ',
            'All their contents will be deleted from your system.',
            'Do you really want to uninstall them?',
        ], confirm['text'])

        ui = confirm['actions'][0]['fixed'][0]
        self.assertEqual(db_ids, ui['db_ids'])
        self.assertEqual([
            {'type': 'set_variable', 'target': 'manuals/one', 'value': 'false'},
            {'type': 'set_variable', 'target': 'manuals/two', 'value': 'false'},
            {'type': 'set_variable', 'target': 'some_flag', 'value': 'true'},
            {'type': 'navigate', 'target': 'back'},
        ], ui['on_success'])

    def test_uninstall_db_action_artwork___holds_while_any_of_its_databases_is_installed_and_resets_each_of_them(self):
        db_ids = ['artwork/one', 'artwork/two']
        extra = [{'type': 'set_variable', 'target': 'some_flag', 'value': 'true'}]

        action = uninstall_db_action_artwork(db_ids, 'Game Artwork', on_success=lambda then: [*extra, *then])

        self.assertEqual({'type': 'any_database_installed', 'db_ids': db_ids}, action['if'])
        confirm = action['chain'][0]
        self.assertEqual([
            'This will uninstall 2 artwork databases.',
            ' ',
            'All their contents will be deleted from your system.',
            'Do you really want to uninstall them?',
        ], confirm['text'])

        ui = confirm['actions'][0]['fixed'][0]
        self.assertEqual(db_ids, ui['db_ids'])
        self.assertEqual([
            {'type': 'set_variable', 'target': 'artwork/one', 'value': 'false'},
            {'type': 'set_variable', 'target': 'artwork/two', 'value': 'false'},
            {'type': 'set_variable', 'target': 'some_flag', 'value': 'true'},
            {'type': 'navigate', 'target': 'back'},
        ], ui['on_success'])

    def test_other_cores_entries___are_in_expected_order(self):
        entries = self.model['items']['other_cores_menu']['entries']

        self.assertEqual([
            '# Coin-Op Collection',
            '# RetroAchievements Cores',
            '# Physical CD Support',
            '# Unofficial Distribution',
            '# Arcade Offset',
            '# LLAPI Forks Folder',
            '# Y/C Builds',
            '# Paprium MegaDrive',
            '# MMS2 GB Core',
            '# Alt Cores',
            '# Dual RAM Console Cores',
            '# MegaVGMDrive',
            '# Hybrid Cores',
        ], [entry.get('title') for entry in entries])

    def test_hybrid_cores_entries___are_in_expected_order(self):
        menu = self.model['items']['hybrid_cores_menu']

        self.assertEqual('Hybrid Cores', menu['header'])
        self.assertEqual([
            'MultiDatabases/maldita-castilla',
            'MultiDatabases/sonic-mania',
            'MultiDatabases/dreamster',
            'nds4mister',
            'MultiDatabases/duke3d',
            'MultiDatabases/mister-quake',
            'MultiDatabases/diablo',
            'MultiDatabases/nblood',
            'MultiDatabases/solarus',
            'MultiDatabases/3s-arm',
            'MiSTerOrganize/MiSTer_Frontier',
        ], list(menu['variables']))
        self.assertEqual([
            '# Maldita Castilla MiSTer',
            '# Sonic Mania MiSTer',
            '# DreamSTer',
            '# NDS4MiSTer',
            '# MiSTer Duke3D',
            '# MiSTer Quake',
            '# Diablo MiSTer',
            '# NBlood MiSTer',
            '# Solarus MiSTer',
            '# 3S-ARM',
            '# MiSTer Frontier',
        ], [entry.get('title') for entry in menu['entries']])
        self.assertEqual([
            '{MultiDatabases/maldita-castilla:enabled} Ready-to-play arcade action game',
            '{MultiDatabases/sonic-mania:enabled} Sonic Mania native port',
            '{MultiDatabases/dreamster:enabled} Experimental Dreamcast emulator',
            '{nds4mister:enabled} Experimental Nintendo DS core',
            '{MultiDatabases/duke3d:enabled} Duke Nukem 3D engine port',
            '{MultiDatabases/mister-quake:enabled} Quake engine port',
            '{MultiDatabases/diablo:enabled} Diablo and Hellfire engine port',
            '{MultiDatabases/nblood:enabled} Blood engine port',
            '{MultiDatabases/solarus:enabled} Solarus 2D action-RPG engine',
            '{MultiDatabases/3s-arm:enabled} Street Fighter III: 3rd Strike port',
            '{MiSTerOrganize/MiSTer_Frontier:enabled} PICO-8 and OpenBOR engine ports',
        ], [entry.get('description') for entry in menu['entries']])

    def test_file_dependent_core_entries___when_enabling___show_paths_and_preselect_no(self):
        for title, (variable, paths) in _FILE_DEPENDENT_CORE_PATHS.items():
            with self.subTest(title=title):
                app = self._execute_multidatabase_action(title, variable, 'false')

                self.assertEqual('false', app.ui.get_value(variable))
                self.assertEqual(1, len(app.confirms))
                confirm = app.confirms[0]
                self.assertEqual(f"Enable {title.removeprefix('# ')}?", confirm['header'])
                self.assertEqual('No', confirm['preselected_action'])
                prompt = ' '.join(confirm['text'])
                for path in paths:
                    self.assertIn(path, prompt)

    def test_software_database_enable_confirmations___contain_the_authoritative_description(self):
        for title, expected_description in _SOFTWARE_DATABASE_DESCRIPTIONS.items():
            with self.subTest(title=title):
                variable = _SOFTWARE_DATABASE_VARIABLES[title]
                app = self._execute_multidatabase_action(title, variable, 'false')

                self.assertIn(expected_description, app.confirms[0]['text'])

    def test_software_database_info___starts_with_the_authoritative_confirmation_description(self):
        for title, expected_description in _SOFTWARE_DATABASE_DESCRIPTIONS.items():
            with self.subTest(title=title):
                info = self._execute_core_info(title)

                self.assertEqual(expected_description, info.messages[0]['text'][0])

    def test_special_core_menu_locations___are_identical_in_enable_confirmation_and_info(self):
        self._assert_core_menu_location(
            '# Paprium MegaDrive',
            'MultiDatabases/paprium',
            "You can launch Paprium MegaDrive from MiSTer's Custom Cores folder.",
        )
        self._assert_core_menu_location(
            '# MMS2 GB Core',
            'MultiDatabases/mms2-gb',
            "You can launch the MMS2 GB core from Load GB-GBC Cartridge in MiSTer's main menu.",
        )
        self._assert_core_menu_location(
            '# MegaVGMDrive',
            'MultiDatabases/megavgmdrive',
            "You can launch MegaVGMDrive from MiSTer's Custom Cores folder.",
        )
        self._assert_core_menu_location(
            '# DreamSTer',
            'MultiDatabases/dreamster',
            "You can launch DreamSTer from MiSTer's Scripts folder.",
        )
        self._assert_core_menu_location(
            '# NDS4MiSTer',
            'nds4mister',
            "You can launch NDS4MiSTer from MiSTer's Scripts folder.",
        )
        self._assert_core_menu_location(
            '# Sonic Mania MiSTer',
            'MultiDatabases/sonic-mania',
            "You can launch Sonic Mania MiSTer from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# MiSTer Duke3D',
            'MultiDatabases/duke3d',
            "You can launch MiSTer Duke3D from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# MiSTer Quake',
            'MultiDatabases/mister-quake',
            "You can launch MiSTer Quake from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# NBlood MiSTer',
            'MultiDatabases/nblood',
            "You can launch NBlood from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# Diablo MiSTer',
            'MultiDatabases/diablo',
            "You can launch Diablo and Hellfire from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# Maldita Castilla MiSTer',
            'MultiDatabases/maldita-castilla',
            "You can launch Maldita Castilla MiSTer from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# Solarus MiSTer',
            'MultiDatabases/solarus',
            "You can launch Solarus MiSTer from MiSTer's Scripts folder.",
        )
        self._assert_core_menu_location(
            '# 3S-ARM',
            'MultiDatabases/3s-arm',
            "You can launch 3S-ARM from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# MiSTer Frontier',
            'MiSTerOrganize/MiSTer_Frontier',
            "You can launch MiSTer Frontier's cores from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# MiSTer Hi-Fi',
            'MultiDatabases/mister-hifi',
            "You can launch MiSTer Hi-Fi from MiSTer's Scripts folder.",
        )
        self._assert_core_menu_location(
            '# MiSTerFin',
            'MultiDatabases/misterfin',
            "You can launch MiSTerFin from MiSTer's Scripts folder.",
        )
        self._assert_core_menu_location(
            '# MiSTer DVD',
            'MultiDatabases/mister-dvd',
            "You can launch the DVD core from MiSTer's Other folder.",
        )
        self._assert_core_menu_location(
            '# Disc Tools',
            'MultiDatabases/disc-tools',
            "You can launch Disc Tools from MiSTer's Scripts folder.",
        )
        self._assert_core_menu_location(
            '# CIFS Scripts',
            'MultiDatabases/cifs-scripts',
            "You can run cifs_mount and cifs_umount from MiSTer's Scripts folder.",
        )
        self._assert_core_menu_location(
            '# Shmup Deck',
            'MultiDatabases/shmup-deck',
            "Run the shmup_deck script once from MiSTer's Scripts folder to start the service and register it at boot, then open http://shmupdeck.local on your phone.",
        )
        self._assert_core_menu_location(
            '# MiSTer Monitor',
            'chipster6502/MiSTer_monitor_DB',
            "If you're installing MiSTer Monitor for the first time, run MiSTer_Monitor from the Scripts menu once after Update All finishes.",
        )

    def test_database_entries___credit_their_maintainer_in_info_and_enable_confirmation(self):
        for title, maintainer in _DATABASE_MAINTAINERS.items():
            with self.subTest(title=title):
                credit = f'Maintainer: {maintainer}'
                entry = self._entry(self._core_menu(title), title)

                # The credit line must be the only mention of the maintainer, so the
                # surrounding copy never repeats what the credit already says.
                self.assertEqual([credit], _lines_naming(maintainer, self._execute_core_info(title).messages[0]['text']))

                for confirm in _entry_confirms(entry):
                    self.assertEqual([credit], _lines_naming(maintainer, confirm['text']), confirm['header'])

    def test_maintainer_credits___are_separated_from_the_preceding_text_by_a_blank_line(self):
        unseparated = [
            (node.get('header'), text[index - 1])
            for node in gather_all_nodes(self.model)
            if isinstance(node.get('text'), list)
            for text, index in [(node['text'], _maintainer_line_index(node['text']))]
            if index is not None and text[index - 1] != ' '
        ]

        self.assertEqual([], unseparated)

    def test_entry_descriptions___leave_the_maintainer_credit_to_the_info_and_confirmation_texts(self):
        credited_descriptions = [
            f"{entry.get('title')}: {entry.get('description')}"
            for item in self.model['items'].values() for entry in item.get('entries', [])
            if entry and 'Maintainer' in entry.get('description', '')
        ]

        self.assertEqual([], credited_descriptions)

    def test_entries_with_an_info_action___are_the_ones_covered_by_the_maintainer_credits_and_the_kinds_of_notification(self):
        titled_entries = [
            entry.get('title') for item in self.model['items'].values()
            for entry in item.get('entries', []) if entry and 'info' in entry.get('actions', {})
        ]

        self.assertGreaterEqual(len(titled_entries), 20)
        self.assertEqual(sorted([*_DATABASE_MAINTAINERS, *_PATREON_GATED_ENTRIES, *_NOTIFICATION_KIND_TITLES]), sorted(titled_entries))

    def test_patreon_gated_entries___info_ends_with_the_patreon_page_instead_of_a_maintainer_credit(self):
        for title, patreon in _PATREON_GATED_ENTRIES.items():
            with self.subTest(title=title):
                text = self._execute_core_info(title).messages[0]['text']

                self.assertEqual('Public releases are available to everybody.', text[0])
                self.assertEqual(patreon, text[-1])
                self.assertEqual([], [line for line in text if line.startswith('Maintainer:')])

    def test_software_database_info___explains_what_enabling_the_database_installs(self):
        for title in _SOFTWARE_DATABASE_TITLES:
            with self.subTest(title=title):
                info = self._execute_core_info(title)
                text = info.messages[0]['text']

                self.assertGreaterEqual(len(text), 3)
                self.assertIn('Enabling this database installs', ' '.join(text))

    def test_fpga_core_info___does_not_state_that_enabling_installs_the_core_and_launcher(self):
        for title in ('# Paprium MegaDrive', '# MegaVGMDrive'):
            with self.subTest(title=title):
                info = self._execute_core_info(title)

                self.assertNotIn('Enabling this database installs', ' '.join(info.messages[0]['text']))

    def test_file_dependent_core_info___explains_the_experience_it_provides(self):
        for title, experience_phrase in _FILE_DEPENDENT_CORE_EXPERIENCE_PHRASES.items():
            with self.subTest(title=title):
                info = self._execute_core_info(title)

                self.assertIn(experience_phrase, ' '.join(info.messages[0]['text']))

    def test_file_dependent_core_info___states_which_content_must_be_added_manually(self):
        for title, manual_content_phrase in _FILE_DEPENDENT_CORE_MANUAL_CONTENT_PHRASES.items():
            with self.subTest(title=title):
                info = self._execute_core_info(title)

                self.assertIn(manual_content_phrase, ' '.join(info.messages[0]['text']))

    def test_file_dependent_core_entries___when_no_is_selected___remain_disabled(self):
        for title, (variable, _paths) in _FILE_DEPENDENT_CORE_PATHS.items():
            with self.subTest(title=title):
                app = self._execute_multidatabase_action(title, variable, 'false', confirm_action_title='No')

                self.assertEqual('false', app.ui.get_value(variable))
                self.assertEqual([], app.mister_ini_effects)

    def test_file_dependent_core_entries___when_disabling___disable_without_confirmation(self):
        for title, (variable, _paths) in _FILE_DEPENDENT_CORE_PATHS.items():
            with self.subTest(title=title):
                app = self._execute_multidatabase_action(title, variable, 'true')

                self.assertEqual('false', app.ui.get_value(variable))
                self.assertEqual([], app.confirms)
                self.assertEqual([], app.mister_ini_effects)

    def test_mister_frontier_entry___when_yes_is_selected___enables(self):
        variable = 'MiSTerOrganize/MiSTer_Frontier'

        app = self._execute_multidatabase_action(
            '# MiSTer Frontier',
            variable,
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value(variable))
        self.assertEqual([], app.mister_ini_effects)
        info = self._execute_core_info('# MiSTer Frontier')
        text = ' '.join(info.messages[0]['text'])
        self.assertIn('PICO-8 carts', text)
        self.assertIn('OpenBOR games', text)

    def test_dreamster_entry___when_yes_is_selected___enables_and_identifies_emulator_in_info(self):
        app = self._execute_multidatabase_action(
            '# DreamSTer',
            'MultiDatabases/dreamster',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/dreamster'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)
        info = self._execute_core_info('# DreamSTer')
        self.assertEqual('DreamSTer', info.messages[0]['header'])
        self.assertIn('minicast', ' '.join(info.messages[0]['text']))

    def test_nds4mister_entry___when_yes_is_selected___enables_without_mister_ini_edits(self):
        app = self._execute_multidatabase_action('# NDS4MiSTer', 'nds4mister', 'false', confirm_action_title='Yes')

        self.assertEqual('true', app.ui.get_value('nds4mister'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)

    def test_dreamster_entry___when_disabling___rotates_without_message(self):
        app = self._execute_multidatabase_action('# DreamSTer', 'MultiDatabases/dreamster', 'true')

        self.assertEqual('false', app.ui.get_value('MultiDatabases/dreamster'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)

    def test_duke3d_entry___when_yes_is_selected___arms_ini_sections_and_identifies_recompilation_in_info(self):
        app = self._execute_multidatabase_action(
            '# MiSTer Duke3D',
            'MultiDatabases/duke3d',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/duke3d'))
        self.assertEqual([], app.messages)
        self.assertEqual([
            {'type': 'mister_ini_add', 'variable': 'MultiDatabases/duke3d',
             'target': {'DUKE3D': {'main': 'Mister_duke3d', 'vga_scaler': '0'},
                        'Mister_duke3d': {'main': 'Mister_duke3d', 'vga_scaler': '0'}}},
        ], app.mister_ini_effects)
        info = self._execute_core_info('# MiSTer Duke3D')
        self.assertIn('Duke Nukem 3D engine runtime', ' '.join(info.messages[0]['text']))

    def test_duke3d_entry___when_disabling___rotates_without_firing_anything(self):
        app = self._execute_multidatabase_action('# MiSTer Duke3D', 'MultiDatabases/duke3d', 'true')

        self.assertEqual('false', app.ui.get_value('MultiDatabases/duke3d'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)

    def test_megavgmdrive_entry___when_yes_is_selected___enables_and_identifies_fpga_player_in_info(self):
        entry = self._entry('other_cores_menu', '# MegaVGMDrive')
        app = self._execute_multidatabase_action(
            '# MegaVGMDrive',
            'MultiDatabases/megavgmdrive',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/megavgmdrive'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)
        self.assertEqual('{MultiDatabases/megavgmdrive:enabled} MD VGM music player core', entry['description'])
        info = self._execute_core_info('# MegaVGMDrive')
        self.assertIn('Standalone FPGA music-player core', ' '.join(info.messages[0]['text']))
        self.assertIn('hardware jukebox', ' '.join(info.messages[0]['text']))

    def test_quake_entry___when_yes_is_selected___arms_ini_sections_and_identifies_recompilation_in_info(self):
        app = self._execute_multidatabase_action(
            '# MiSTer Quake',
            'MultiDatabases/mister-quake',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/mister-quake'))
        self.assertEqual([], app.messages)
        self.assertEqual([
            {'type': 'mister_ini_add', 'variable': 'MultiDatabases/mister-quake',
             'target': {'Quake': {'main': 'MiSTer_Quake', 'vga_scaler': '0'},
                        'MiSTer_Quake': {'main': 'MiSTer_Quake', 'vga_scaler': '0'}}},
        ], app.mister_ini_effects)
        info = self._execute_core_info('# MiSTer Quake')
        self.assertIn('Quake engine runtime', ' '.join(info.messages[0]['text']))

    def test_diablo_entry___when_yes_is_selected___enables_without_ini_edits_and_lists_the_retail_archives(self):
        app = self._execute_multidatabase_action('# Diablo MiSTer', 'MultiDatabases/diablo', 'false', confirm_action_title='Yes')

        self.assertEqual('true', app.ui.get_value('MultiDatabases/diablo'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)
        confirmation = ' '.join(app.confirms[0]['text'])
        self.assertIn('DIABDAT.MPQ', confirmation)
        for archive in ('hellfire.mpq', 'hfmonk.mpq', 'hfmusic.mpq', 'hfvoice.mpq'):
            self.assertIn(archive, confirmation)
        self.assertIn('games/Diablo/', confirmation)
        self.assertNotIn('shareware', confirmation)

    def test_nblood_entry___when_yes_is_selected___arms_ini_sections_and_identifies_source_port_in_info(self):
        app = self._execute_multidatabase_action(
            '# NBlood MiSTer',
            'MultiDatabases/nblood',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/nblood'))
        self.assertEqual([], app.messages)
        confirmation = ' '.join(app.confirms[0]['text'])
        self.assertIn('movie/ for cutscenes', confirmation)
        self.assertIn('BLOOD000.DEM through BLOOD003.DEM for demos', confirmation)
        self.assertIn('addons/Cryptic Passage/', confirmation)
        self.assertIn('BLOOD.INI', confirmation)
        self.assertIn('BLOOD.RFF', confirmation)
        self.assertIn('GUI.RFF', confirmation)
        self.assertIn('SOUNDS.RFF', confirmation)
        self.assertIn('SURFACE.DAT', confirmation)
        self.assertIn('VOXEL.DAT', confirmation)
        self.assertIn('TILES000.ART through TILES017.ART', confirmation)
        self.assertIn('games/NBlood/', confirmation)
        self.assertNotIn('games/NBlood/movie/', confirmation)
        self.assertEqual([
            {'type': 'mister_ini_add', 'variable': 'MultiDatabases/nblood',
             'target': {'NBlood': {'main': 'Mister_NBlood'},
                        'Mister_NBlood': {'main': 'Mister_NBlood'}}},
        ], app.mister_ini_effects)
        info = self._execute_core_info('# NBlood MiSTer')
        self.assertIn('Blood engine runtime', ' '.join(info.messages[0]['text']))

    def test_maldita_castilla_entry___when_enabling___welcomes_with_included_game_and_preselects_yes(self):
        app = self._execute_multidatabase_action('# Maldita Castilla MiSTer', 'MultiDatabases/maldita-castilla', 'false')

        self.assertEqual('false', app.ui.get_value('MultiDatabases/maldita-castilla'))
        self.assertEqual(1, len(app.confirms))
        confirm = app.confirms[0]
        self.assertEqual('Enable Maldita Castilla MiSTer?', confirm['header'])
        self.assertEqual('Yes', confirm['preselected_action'])
        license_text = "Locomalito publishes the included original game under the CC BY-NC-ND 4.0 license, so it is ready to play right after updating."
        ex_text = 'For more content, you can get the commercial Maldita Castilla EX separately.'
        self.assertIn(license_text, confirm['text'])
        self.assertEqual(confirm['text'].index(license_text) + 1, confirm['text'].index(ex_text))

    def test_maldita_castilla_entry___when_yes_is_selected___enables_and_arms_ini_section(self):
        app = self._execute_multidatabase_action(
            '# Maldita Castilla MiSTer',
            'MultiDatabases/maldita-castilla',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/maldita-castilla'))
        self.assertEqual([], app.messages)
        self.assertEqual([
            {'type': 'mister_ini_add', 'variable': 'MultiDatabases/maldita-castilla',
             'target': {'Maldita Castilla': {
                 'main': '/media/fat/games/gmloader/platform/MiSTer_hybrid',
             }}},
        ], app.mister_ini_effects)
        info = self._execute_core_info('# Maldita Castilla MiSTer')
        text = info.messages[0]['text']
        license_text = "Locomalito publishes the included original game under the CC BY-NC-ND 4.0 license, so it is ready to play right after updating."
        ex_text = 'For more content, you can get the commercial Maldita Castilla EX separately.'
        self.assertIn('installs the complete game', ' '.join(text))
        self.assertIn("You can launch Maldita Castilla MiSTer from MiSTer's Other folder.", text)
        self.assertIn(license_text, text)
        self.assertEqual(text.index(license_text) + 1, text.index(ex_text))

    def test_maldita_castilla_entry___when_no_is_selected___remains_disabled(self):
        app = self._execute_multidatabase_action(
            '# Maldita Castilla MiSTer',
            'MultiDatabases/maldita-castilla',
            'false',
            confirm_action_title='No',
        )

        self.assertEqual('false', app.ui.get_value('MultiDatabases/maldita-castilla'))
        self.assertEqual([], app.mister_ini_effects)

    def test_maldita_castilla_entry___when_disabling___rotates_without_confirmation(self):
        app = self._execute_multidatabase_action('# Maldita Castilla MiSTer', 'MultiDatabases/maldita-castilla', 'true')

        self.assertEqual('false', app.ui.get_value('MultiDatabases/maldita-castilla'))
        self.assertEqual([], app.confirms)
        self.assertEqual([], app.mister_ini_effects)

    def test_mms2_gb_entry___when_yes_is_selected___enables_and_exposes_hardware_requirements_as_info(self):
        app = self._execute_multidatabase_action(
            '# MMS2 GB Core',
            'MultiDatabases/mms2-gb',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/mms2-gb'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)
        info = self._execute_core_info('# MMS2 GB Core')
        self.assertIn('Heber Multisystem 2', ' '.join(info.messages[0]['text']))
        self.assertIn('USER button', ' '.join(info.messages[0]['text']))

    def test_paprium_entry___when_yes_is_selected___enables_and_identifies_fpga_core_in_info(self):
        app = self._execute_multidatabase_action(
            '# Paprium MegaDrive',
            'MultiDatabases/paprium',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/paprium'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)
        info = self._execute_core_info('# Paprium MegaDrive')
        text = ' '.join(info.messages[0]['text'])
        self.assertIn('Standalone FPGA Mega Drive core built for Paprium.', text)
        self.assertIn('Its launcher loads the Little-Man Firmware and then your ROM if it is named Paprium.md; otherwise, pick your ROM from the OSD.', text)
        self.assertNotIn('WAV', text)

    def test_cifs_scripts_entry___is_immediately_below_anime0t4ku_mister_scripts(self):
        titles = [entry.get('title') for entry in self.model['items']['tools_and_scripts_menu']['entries']]

        self.assertEqual(titles.index('# Anime0t4ku MiSTer Scripts') + 1, titles.index('# CIFS Scripts'))

    def test_cifs_scripts_enable_confirmation___warns_in_red_that_the_scripts_are_overwrite_protected_and_what_it_means(self):
        entry = self._entry(self._core_menu('# CIFS Scripts'), '# CIFS Scripts')
        confirm = _entry_confirms(entry)[0]

        text = ' '.join(confirm['text'])

        self.assertEqual('red', confirm['alert_level'])

        self.assertIn('WARNING: cifs_mount.sh and cifs_umount.sh are overwrite protected.', text)
        self.assertIn('This means a script already installed on your MiSTer is never replaced, so it stops receiving new versions.', text)
        self.assertIn('To get a new version, delete the script and run Update All again. Settings edited inside the script get lost.', text)
        self.assertIn('Updates never touch Scripts/cifs_mount.ini, so settings saved there are kept.', text)

    def test_mister_dvd_entry___is_immediately_below_cifs_scripts(self):
        titles = [entry.get('title') for entry in self.model['items']['tools_and_scripts_menu']['entries']]

        self.assertEqual(titles.index('# CIFS Scripts') + 1, titles.index('# MiSTer DVD'))

    def test_mister_monitor_entry___is_immediately_above_mister_hi_fi(self):
        titles = [entry.get('title') for entry in self.model['items']['tools_and_scripts_menu']['entries']]

        self.assertEqual(titles.index('# MiSTer Monitor') + 1, titles.index('# MiSTer Hi-Fi'))

    def test_mister_dvd_entry___when_yes_is_selected___enables_and_selects_its_custom_main(self):
        entry = self._entry('tools_and_scripts_menu', '# MiSTer DVD')
        app = self._execute_multidatabase_action(
            '# MiSTer DVD',
            'MultiDatabases/mister-dvd',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/mister-dvd'))
        self.assertEqual([], app.messages)
        self.assertEqual([
            {'type': 'mister_ini_add', 'variable': 'MultiDatabases/mister-dvd',
             'target': {'DVD': {'main': 'MiSTer_DVDcss'}}},
        ], app.mister_ini_effects)
        self.assertEqual(
            '{MultiDatabases/mister-dvd:enabled} DVD-Video, VCD and SVCD player',
            entry['description'],
        )
        text = ' '.join(self._execute_core_info('# MiSTer DVD').messages[0]['text'])
        self.assertIn('DVD core and custom MiSTer Main', text)
        self.assertNotIn('libdvdcss', text)
        self.assertNotIn('install_dvdcss', text)

    def test_mister_dvd_entry___enable_confirmation___states_media_and_drive_requirements(self):
        app = self._execute_multidatabase_action('# MiSTer DVD', 'MultiDatabases/mister-dvd', 'false')

        self.assertEqual('false', app.ui.get_value('MultiDatabases/mister-dvd'))
        self.assertIn('MiSTer DVD requires your own DVD, VCD, SVCD or ISO media.', app.confirms[0]['text'])
        self.assertIn('Physical discs require a USB DVD drive connected to your MiSTer.', app.confirms[0]['text'])
        self.assertNotIn('libdvdcss', ' '.join(app.confirms[0]['text']))
        self.assertNotIn('install_dvdcss', ' '.join(app.confirms[0]['text']))

    def test_mister_dvd_entry___uninstall_removes_its_custom_main_selection(self):
        entry = self._entry('tools_and_scripts_menu', '# MiSTer DVD')
        uninstall_ui = entry['actions']['uninstall']['chain'][0]['actions'][0]['fixed'][0]

        self.assertIn(
            {'type': 'mister_ini_del', 'immediate': True, 'variable': 'MultiDatabases/mister-dvd',
             'target': {'DVD': {'main': 'MiSTer_DVDcss'}}},
            uninstall_ui['on_success'],
        )

    def test_disc_tools_entry___when_yes_is_selected___enables_and_identifies_its_helper_binaries_in_info(self):
        entry = self._entry('tools_and_scripts_menu', '# Disc Tools')
        app = self._execute_multidatabase_action(
            '# Disc Tools',
            'MultiDatabases/disc-tools',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/disc-tools'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)
        self.assertEqual('{MultiDatabases/disc-tools:enabled} Rip and burn CDs on your MiSTer', entry['description'])
        text = ' '.join(self._execute_core_info('# Disc Tools').messages[0]['text'])
        self.assertIn('cdrdao, cue2toc, toc2cue, chdman and xorriso', text)
        self.assertIn('MSU1 and MD+ sets', text)

    def test_disc_tools_entry___enable_confirmation___states_the_optical_drive_requirement(self):
        app = self._execute_multidatabase_action('# Disc Tools', 'MultiDatabases/disc-tools', 'false')

        self.assertEqual('false', app.ui.get_value('MultiDatabases/disc-tools'))
        self.assertIn('Disc Tools requires an optical drive connected to your MiSTer.', app.confirms[0]['text'])
        self.assertIn('Burning also requires writable discs; a used CD-RW is erased before burning.', app.confirms[0]['text'])

    def test_retroaccount_menu___lists_coin_op_integration_right_after_jotego___and_its_message_states_what_the_benefit_does(self):
        entries = self.model['items']['retroaccount_account_menu']['entries']
        titles = [entry.get('title') for entry in entries]
        self.assertEqual(titles.index('# JOTEGO Patreon Access') + 1, titles.index('# Coin-Op Integration'))

        entry = entries[titles.index('# Coin-Op Integration')]
        self.assertEqual('{retroaccount_coin_op_access}', entry['description'])
        message = entry['actions']['ok'][0]
        self.assertEqual('Coin-Op Collection Integration', message['header'])
        self.assertIn("With this benefit, your license key coinopkey.zip is installed automatically, so you don't have to download it and copy it by hand every time it gets renewed.", message['text'])
        self.assertIn('{retroaccount_coin_op_access_support}', message['text'])

    def test_shmup_deck_entry___is_immediately_below_disc_tools_and_its_confirmation_warns_in_red_about_the_always_on_footprint(self):
        titles = [entry.get('title') for entry in self.model['items']['tools_and_scripts_menu']['entries']]
        self.assertEqual(titles.index('# Disc Tools') + 1, titles.index('# Shmup Deck'))

        app = self._execute_multidatabase_action('# Shmup Deck', 'MultiDatabases/shmup-deck', 'false')

        self.assertEqual('false', app.ui.get_value('MultiDatabases/shmup-deck'))
        self.assertEqual('red', app.confirms[0]['alert_level'])
        self.assertIn("WARNING: Shmup Deck keeps a runtime on at all times on MiSTer's ARM processor, using about 14 to 18 MB of the ~500 MB of RAM available to Linux, and up to 25 MB while it rescans your games.", app.confirms[0]['text'])
        self.assertIn("This can affect the performance of other programs and even cores.", app.confirms[0]['text'])

    def test_other_dependency_confirmations___keep_the_default_alert_level(self):
        app = self._execute_multidatabase_action('# Disc Tools', 'MultiDatabases/disc-tools', 'false')

        self.assertNotIn('alert_level', app.confirms[0])

    def test_mister_monitor_entry___enable_confirmation___leads_with_the_screen_guidance(self):
        app = self._execute_multidatabase_action('# MiSTer Monitor', 'chipster6502/MiSTer_monitor_DB', 'false')

        self.assertEqual('false', app.ui.get_value('chipster6502/MiSTer_monitor_DB'))
        self.assertEqual('Check the chipster6502/MiSTer_monitor repository at GitHub to learn which screen to get and how to set it up.', app.confirms[0]['text'][1])

    def test_mister_monitor_entry___when_yes_is_selected___enables_and_points_to_the_upstream_repository_in_info(self):
        entry = self._entry('tools_and_scripts_menu', '# MiSTer Monitor')
        app = self._execute_multidatabase_action(
            '# MiSTer Monitor',
            'chipster6502/MiSTer_monitor_DB',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('chipster6502/MiSTer_monitor_DB'))
        self.assertEqual([], app.messages)
        self.assertEqual([], app.mister_ini_effects)
        self.assertEqual('{chipster6502/MiSTer_monitor_DB:enabled} Live game art on a separate screen', entry['description'])
        text = ' '.join(self._execute_core_info('# MiSTer Monitor').messages[0]['text'])
        self.assertIn('the chipster6502/MiSTer_monitor repository at GitHub explains which one to get and how to set it up', text)

    def test_mister_monitor_entry___when_enabled_without_select_all_artwork___offers_artwork_selection(self):
        app = self._execute_multidatabase_action(
            '# MiSTer Monitor',
            'chipster6502/MiSTer_monitor_DB',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('chipster6502/MiSTer_monitor_DB'))
        self.assertEqual(2, len(app.confirms))
        prompt = app.confirms[1]
        self.assertEqual('Enable Game Artwork DBs?', prompt['header'])
        self.assertEqual('Yes', prompt['preselected_action'])
        self.assertIn('MiSTer Monitor uses Game Artwork DBs', prompt['text'][0])
        self.assertEqual(
            [{'type': 'navigate', 'target': 'game_artwork_db_menu'}],
            next(action for action in prompt['actions'] if action['title'] == 'Yes')['fixed'],
        )
        self.assertEqual(
            [{'type': 'navigate', 'target': 'back'}],
            next(action for action in prompt['actions'] if action['title'] == 'No')['fixed'],
        )

    def test_mister_monitor_entry___when_enabled_with_select_all_artwork___skips_artwork_selection_offer(self):
        entry = self._entry('tools_and_scripts_menu', '# MiSTer Monitor')
        app = self._execute_tools_action(
            entry['actions']['ok'],
            {
                'chipster6502/MiSTer_monitor_DB': 'false',
                'chipster6502_artwork_dbs_general_selector': 'true',
            },
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('chipster6502/MiSTer_monitor_DB'))
        self.assertEqual(1, len(app.confirms))

    def test_physical_disc_entry___when_enabling___arms_cd_section_without_message_and_exposes_info(self):
        app = self._execute_multidatabase_action('# Physical CD Support', 'MultiDatabases/physical-disc', 'false')

        self.assertEqual('true', app.ui.get_value('MultiDatabases/physical-disc'))
        self.assertEqual([], app.messages)
        self.assertEqual([
            {'type': 'mister_ini_add', 'variable': 'MultiDatabases/physical-disc',
             'target': {'A0CD-*': {'main': 'MiSTer_Physical-CD'}}},
        ], app.mister_ini_effects)
        info = self._execute_core_info('# Physical CD Support')
        self.assertIn('USB CD-drive', ' '.join(info.messages[0]['text']))
        self.assertIn('Zaparoo', ' '.join(info.messages[0]['text']))

    def test_sonic_mania_entry___when_yes_is_selected___arms_ini_sections_and_identifies_recompilation_in_info(self):
        app = self._execute_multidatabase_action(
            '# Sonic Mania MiSTer',
            'MultiDatabases/sonic-mania',
            'false',
            confirm_action_title='Yes',
        )

        self.assertEqual('true', app.ui.get_value('MultiDatabases/sonic-mania'))
        self.assertEqual([], app.messages)
        self.assertEqual([
            {'type': 'mister_ini_add', 'variable': 'MultiDatabases/sonic-mania',
             'target': {'Sonic Mania': {'main': 'MiSTer_SonicMania'},
                        'Sonic Mania (4:3)': {'main': 'MiSTer_SonicMania'}}},
        ], app.mister_ini_effects)
        info = self._execute_core_info('# Sonic Mania MiSTer')
        self.assertIn('RSDKv5 runtime', ' '.join(info.messages[0]['text']))
        self.assertIn('16:9 and 4:3 display cores', ' '.join(info.messages[0]['text']))

    def test_file_dependent_core_info___does_not_repeat_confirmation_paths(self):
        for title, (_variable, paths) in _FILE_DEPENDENT_CORE_PATHS.items():
            with self.subTest(title=title):
                info = self._execute_core_info(title)
                text = ' '.join(info.messages[0]['text'])

                for path in paths:
                    self.assertNotIn(path, text)

    def _assert_core_menu_location(self, title, variable, expected_location):
        app = self._execute_multidatabase_action(title, variable, 'false')
        info = self._execute_core_info(title)

        self.assertIn(expected_location, app.confirms[0]['text'])
        self.assertIn(expected_location, info.messages[0]['text'])

    def _execute_multidatabase_action(self, title, variable, value, confirm_action_title=None):
        menu = self._core_menu(title)
        entry = self._entry(menu, title)
        return self._execute_tools_action(
            entry['actions']['ok'],
            {variable: value},
            confirm_action_title=confirm_action_title,
            entrypoint=menu,
            initial_history=['main_menu_login'] + (['other_cores_menu'] if menu == 'hybrid_cores_menu' else []),
        )

    def _execute_core_info(self, title):
        menu = self._core_menu(title)
        entry = self._entry(menu, title)
        return self._execute_tools_action(
            entry['actions']['info'],
            {},
            entrypoint=menu,
            initial_history=['main_menu_login'] + (['other_cores_menu'] if menu == 'hybrid_cores_menu' else []),
        )

    def _core_menu(self, title):
        menus = [
            menu for menu, item in self.model['items'].items()
            for entry in item.get('entries', [])
            if entry and entry.get('title') == title
        ]

        self.assertEqual(1, len(menus), f'{title} should live in exactly one menu, found: {menus}')
        return menus[0]

    def test_coin_op_releases_entry___info_explains_that_beta_and_alpha_need_patreon_support(self):
        text = self._execute_core_info('# Releases').messages[0]['text']

        self.assertIn('Beta and Alpha releases only work for Coin-Op Collection Patreon supporters.', text)
        self.assertIn('Alpha also includes the Beta releases.', text)
        self.assertIn('Auto follows the Coin-Op benefit of your RetroAccount.', text)

    def test_jt_private_releases_entry___info_explains_that_private_releases_need_patreon_support(self):
        text = self._execute_core_info('# Install Private Releases').messages[0]['text']

        self.assertIn('Private releases only work for JOTEGO Patreon supporters.', text)
        self.assertIn('Auto follows the JOTEGO benefit of your RetroAccount.', text)

    def test_coin_op_releases_entry___cycles_auto_public_beta_alpha_and_back_to_auto_with_the_benefit_releases(self):
        entry = self._entry('coin_op_collection_menu', '# Releases')
        self.assertEqual('{coin_op_collection_releases_auto:coin_op_collection_releases_text}', entry['description'])

        state = {'coin_op_collection_releases_auto': 'true', 'coin_op_collection_releases': 'public', 'retroaccount_coin_op_benefit_releases': 'beta'}
        expected = [('false', 'public'), ('false', 'beta'), ('false', 'alpha'), ('true', 'beta'), ('false', 'public')]
        for step in expected:
            app = self._execute_tools_action(entry['actions']['ok'], state, entrypoint='coin_op_collection_menu')
            state = {key: app.ui.get_value(key) for key in state}
            self.assertEqual(step, (state['coin_op_collection_releases_auto'], state['coin_op_collection_releases']))

    def test_coin_op_releases_entry___back_to_auto_without_a_known_benefit___falls_back_to_public(self):
        entry = self._entry('coin_op_collection_menu', '# Releases')
        state = {'coin_op_collection_releases_auto': 'false', 'coin_op_collection_releases': 'alpha', 'retroaccount_coin_op_benefit_releases': 'public'}

        app = self._execute_tools_action(entry['actions']['ok'], state, entrypoint='coin_op_collection_menu')

        self.assertEqual('true', app.ui.get_value('coin_op_collection_releases_auto'))
        self.assertEqual('public', app.ui.get_value('coin_op_collection_releases'))

    def test_jtcores_and_coin_op_enable_entries___offer_no_info(self):
        for menu, title in (('jtcores_menu', '# JTCORES Enabled'), ('coin_op_collection_menu', '# Coin-Op')):
            self.assertNotIn('info', self._entry(menu, title)['actions'], f'{menu}: {title}')

    def test_linux_updates_entry___shows_the_update_linux_variable_as_on_or_off(self):
        entry = self._entry('system_options_menu', '# Linux Updates')

        self.assertEqual('{update_linux:onoff}', entry['description'])
        self.assertEqual({'group': 'mister_section', 'default': 'true', 'values': ['true', 'false']}, self.model['items']['system_options_menu']['variables']['update_linux'])

    def _execute_linux_updates_action(self, update_linux, main_updater):
        return self._execute_tools_action(
            self._entry('system_options_menu', '# Linux Updates')['actions']['ok'],
            {'update_linux': update_linux, 'main_updater': main_updater},
            entrypoint='system_options_menu',
        )

    def test_linux_updates_entry___when_enabling_with_main_distribution_disabled___explains_that_linux_comes_from_it(self):
        app = self._execute_linux_updates_action('false', 'false')

        self.assertEqual('true', app.ui.get_value('update_linux'))
        self.assertEqual('false', app.ui.get_value('main_updater'))
        self.assertEqual(1, len(app.messages))
        self.assertEqual('Linux Updates', app.messages[0]['header'])
        self.assertEqual([
            'Linux updates come from the Main Distribution, which is disabled.',
            'Enable the Main Distribution too to get Linux updates.',
        ], app.messages[0]['text'])

    def test_linux_updates_entry___when_enabling_with_main_distribution_enabled___shows_no_message(self):
        app = self._execute_linux_updates_action('false', 'true')

        self.assertEqual('true', app.ui.get_value('update_linux'))
        self.assertEqual([], app.messages)

    def test_linux_updates_entry___when_disabling_with_main_distribution_disabled___shows_no_message(self):
        app = self._execute_linux_updates_action('true', 'false')

        self.assertEqual('false', app.ui.get_value('update_linux'))
        self.assertEqual([], app.messages)

    def test_database_manager_entry___opens_the_database_manager_section(self):
        entry = self._entry('system_options_menu', '# Database Manager')

        self.assertEqual([{'type': 'navigate', 'target': 'database_manager_menu'}], entry['actions']['ok'])
        self.assertEqual('database_manager', self.model['items']['database_manager_menu']['ui'])
        self.assertEqual('Database Manager', self.model['items']['database_manager_menu']['header'])

    def test_notifications_entry___opens_the_notifications_menu_and_shows_whether_each_kind_of_notification_is_on(self):
        entry = self._entry('system_options_menu', '# Notifications')

        self.assertEqual([{'type': 'navigate', 'target': 'notifications_menu'}], entry['actions']['ok'])
        self.assertEqual('Advisories: {advisories_enabled:onoff}, News: {news_enabled:onoff}', entry['description'])
        self.assertEqual('dialog_sub_menu_info', self.model['items']['notifications_menu']['type'])
        self.assertEqual('Notifications', self.model['items']['notifications_menu']['header'])

    def test_notifications_entry___is_immediately_above_the_database_manager(self):
        titles = [entry.get('title') for entry in self.model['items']['system_options_menu']['entries']]
        index = titles.index('# Notifications')

        self.assertEqual(['# Notifications', '# Database Manager'], titles[index:index + 2])

    def test_notifications_menu___has_one_entry_for_each_kind_of_notification_which_are_the_advisories_and_the_news(self):
        self.assertEqual(['# Advisories', '# News'], [entry['title'] for entry in self.model['items']['notifications_menu']['entries']])

    def test_advisories_entry___shows_the_advisories_enabled_variable_as_on_or_off(self):
        entry = self._entry('notifications_menu', '# Advisories')

        self.assertEqual('{advisories_enabled:onoff}', entry['description'])
        self.assertEqual({'group': 'store', 'default': 'true', 'values': ['false', 'true']}, self.model['items']['notifications_menu']['variables']['advisories_enabled'])

    def test_advisories_entry___when_selected___turns_the_advisories_off_and_back_on(self):
        for before, after in (('true', 'false'), ('false', 'true')):
            with self.subTest(before=before):
                app = self._execute_tools_action(
                    self._entry('notifications_menu', '# Advisories')['actions']['ok'],
                    {'advisories_enabled': before},
                    entrypoint='notifications_menu',
                )

                self.assertEqual(after, app.ui.get_value('advisories_enabled'))
                self.assertEqual([], app.messages)

    def test_advisories_enabled_variable___defaults_to_what_a_new_store_holds(self):
        declaration = gather_variable_declarations(self.model, 'store')['advisories_enabled']
        new_store = LocalStore(make_new_local_store(StoreMigratorTester()))

        self.assertEqual(str(new_store.get_advisories_enabled()).lower(), declaration['default'])

    def test_news_entry___shows_the_news_enabled_variable_as_on_or_off(self):
        entry = self._entry('notifications_menu', '# News')

        self.assertEqual('{news_enabled:onoff}', entry['description'])
        self.assertEqual({'group': 'store', 'default': 'true', 'values': ['false', 'true']}, self.model['items']['notifications_menu']['variables']['news_enabled'])

    def test_news_entry___when_selected___turns_the_news_off_and_back_on_leaving_the_advisories_as_they_were(self):
        for before, after in (('true', 'false'), ('false', 'true')):
            for advisories_enabled in ('true', 'false'):
                with self.subTest(before=before, advisories_enabled=advisories_enabled):
                    app = self._execute_tools_action(
                        self._entry('notifications_menu', '# News')['actions']['ok'],
                        {'news_enabled': before, 'advisories_enabled': advisories_enabled},
                        entrypoint='notifications_menu',
                    )

                    self.assertEqual((after, advisories_enabled), (app.ui.get_value('news_enabled'), app.ui.get_value('advisories_enabled')))
                    self.assertEqual([], app.messages)

    def test_advisories_entry___when_selected___leaves_the_news_as_they_were(self):
        for news_enabled in ('true', 'false'):
            with self.subTest(news_enabled=news_enabled):
                app = self._execute_tools_action(
                    self._entry('notifications_menu', '# Advisories')['actions']['ok'],
                    {'advisories_enabled': 'true', 'news_enabled': news_enabled},
                    entrypoint='notifications_menu',
                )

                self.assertEqual(('false', news_enabled), (app.ui.get_value('advisories_enabled'), app.ui.get_value('news_enabled')))

    def test_news_enabled_variable___defaults_to_what_a_new_store_holds(self):
        declaration = gather_variable_declarations(self.model, 'store')['news_enabled']
        new_store = LocalStore(make_new_local_store(StoreMigratorTester()))

        self.assertEqual(str(new_store.get_news_enabled()).lower(), declaration['default'])

    def test_notifications_menu___says_when_notifications_appear_and_leaves_what_each_kind_is_to_its_info(self):
        self.assertEqual(['Notifications appear when you enter the Settings Screen, before its main menu.'], self.model['items']['notifications_menu']['text'])

    def test_notifications_menu___has_select_info_back_buttons(self):
        menu = dict(self.model['items']['notifications_menu'])
        expand_type(menu, self.model['base_types'])

        self.assertEqual([
            {'title': 'Select', 'type': 'symbol', 'symbol': 'ok'},
            {'title': 'Info', 'type': 'symbol', 'symbol': 'info'},
            {'title': 'Back', 'type': 'fixed', 'fixed': [{'type': 'navigate', 'target': 'back'}]},
        ], menu['actions'])

    def test_advisories_entry___info_says_what_advisories_are_how_long_each_one_keeps_appearing_and_what_turning_them_off_does(self):
        app = self._execute_notifications_info('# Advisories')

        self.assertEqual([('Advisories', [
            'Advisories tell you about something on your system that you may want to act on, like a database that is no longer part of Update All.',
            ' ',
            'Each one appears every time you enter the Settings Screen, until you dismiss it or what it is about is gone.',
            ' ',
            'While Advisories are Off, none appears and none is dismissed: they appear once Advisories are back On.',
        ])], [(message['header'], message['text']) for message in app.messages])

    def test_news_entry___info_says_what_news_are_that_each_one_appears_once_and_what_turning_them_off_does(self):
        app = self._execute_notifications_info('# News')

        self.assertEqual([('News', [
            'News tell you what is new in Update All.',
            ' ',
            'Each one appears once, the first time you enter the Settings Screen after it comes out.',
            ' ',
            'While News are Off, none appears: the ones you did not see appear once News are back On.',
        ])], [(message['header'], message['text']) for message in app.messages])

    def test_info_of_a_kind_of_notification___turns_nothing_off_nor_on(self):
        for title in _NOTIFICATION_KIND_TITLES:
            for advisories_enabled, news_enabled in (('true', 'true'), ('false', 'true'), ('true', 'false'), ('false', 'false')):
                with self.subTest(title=title, advisories_enabled=advisories_enabled, news_enabled=news_enabled):
                    app = self._execute_notifications_info(title, {'advisories_enabled': advisories_enabled, 'news_enabled': news_enabled})

                    self.assertEqual((advisories_enabled, news_enabled), (app.ui.get_value('advisories_enabled'), app.ui.get_value('news_enabled')))

    def test_info_of_a_kind_of_notification___is_titled_after_its_entry(self):
        for title in _NOTIFICATION_KIND_TITLES:
            with self.subTest(title=title):
                self.assertEqual([title[2:]], [message['header'] for message in self._execute_notifications_info(title).messages])

    def _execute_notifications_info(self, title, values=None):
        return self._execute_tools_action(
            self._entry('notifications_menu', title)['actions']['info'],
            {'advisories_enabled': 'true', 'news_enabled': 'true'} if values is None else values,
            entrypoint='notifications_menu',
        )

    def test_last_line_of_advisories_and_news___names_the_menu_that_turns_them_off_and_the_one_that_leads_to_it(self):
        system_options, notifications = (self.model['items'][menu]['header'] for menu in ('system_options_menu', 'notifications_menu'))
        off = self.model['formatters']['onoff']['false']

        self.assertEqual(f'{notifications} like this can be turned {off} in the {notifications} menu of {system_options}.', _NOTIFICATIONS_LAST_LINE)

    def test_jtcores_submenu___has_no_separate_auto_enable_option(self):
        entries = self.model['items']['jtcores_menu']['entries']

        self.assertEqual('# JTCORES Enabled', entries[0]['title'])
        self.assertEqual('# Install Private Releases', entries[1]['title'])
        self.assertEqual(2, len(entries))

    def test_jt_private_releases_entry___cycles_auto_no_yes_and_back_to_auto_with_the_benefit_state(self):
        entry = self.model['items']['jtcores_menu']['entries'][1]
        self.assertEqual('{jtcores_private_releases_auto:download_beta_cores_text}', entry['description'])

        state = {'jtcores_private_releases_auto': 'true', 'download_beta_cores': 'false', 'retroaccount_jtbeta_benefit_active': 'true'}
        expected = [('false', 'false'), ('false', 'true'), ('true', 'true'), ('false', 'false')]
        for step in expected:
            app = self._execute_jt_private_releases_action(**state)
            state = {key: app.ui.get_value(key) for key in state}
            self.assertEqual(step, (state['jtcores_private_releases_auto'], state['download_beta_cores']))

    def test_jt_private_releases_entry___back_to_auto_without_an_active_benefit___turns_private_releases_off(self):
        app = self._execute_jt_private_releases_action(jtcores_private_releases_auto='false', download_beta_cores='true', retroaccount_jtbeta_benefit_active='false')

        self.assertEqual('true', app.ui.get_value('jtcores_private_releases_auto'))
        self.assertEqual('false', app.ui.get_value('download_beta_cores'))

    def test_main_menu___has_frontends_entry_right_above_tools_and_scripts_and_no_analogue_pocket(self):
        for menu in ('main_menu_login', 'main_menu_account'):
            titles = [entry.get('title') for entry in self.model['items'][menu]['entries']]

            self.assertNotIn('# Analogue Pocket', titles, menu)
            self.assertEqual(titles.index('# Other Cores') + 1, titles.index('# Frontends'), menu)
            self.assertEqual(titles.index('# Frontends') + 1, titles.index('# Tools & Scripts'), menu)
            entry = self._entry(menu, '# Frontends')
            self.assertEqual('Turn the MiSTer menu into a console UI', entry['description'], menu)
            self.assertEqual([{'type': 'navigate', 'target': 'frontends_menu'}], entry['actions']['ok'], menu)

    def test_analogue_pocket_entry___is_immediately_below_240p_test_suites_in_tools_and_scripts(self):
        titles = [entry.get('title') for entry in self.model['items']['tools_and_scripts_menu']['entries']]

        self.assertEqual(titles.index('# 240p Test Suites') + 1, titles.index('# Analogue Pocket'))
        entry = self._entry('tools_and_scripts_menu', '# Analogue Pocket')
        self.assertEqual([{'type': 'navigate', 'target': 'analogue_pocket_menu'}], entry['actions']['ok'])

    def test_frontends_menu___explains_the_artwork_selling_point_and_exclusivity_in_its_text(self):
        text = self.model['items']['frontends_menu']['text']

        self.assertEqual([
            'Frontends replace the whole MiSTer menu with a console-like UI: graphical views to browse your systems and games, with artwork and boxart instead of plain file lists.',
        ], text)

    def test_frontends_menu___lists_stock_ui_zaparoo_frontend_and_degauss_as_on_off_entries(self):
        entries = self.model['items']['frontends_menu']['entries']
        tools_titles = [entry.get('title') for entry in self.model['items']['tools_and_scripts_menu']['entries']]

        self.assertEqual(['# Stock MiSTer UI', '# Zaparoo Frontend', '# Degauss'], [entry['title'] for entry in entries])
        self.assertEqual('{stock_mister_ui_active:enabled} The standard MiSTer menu', entries[0]['description'])
        self.assertEqual('{zaparoo_frontend_active:enabled} Customizable hub to browse your games', entries[1]['description'])
        self.assertEqual('{degauss_frontend_active:enabled} Enrich your setup with themes and views', entries[2]['description'])
        self.assertNotIn('uninstall', entries[0]['actions'])
        self.assertIn('info', entries[0]['actions'])
        self.assertNotIn('uninstall', entries[1]['actions'])
        self.assertIn('info', entries[1]['actions'])
        self.assertIn('info', entries[2]['actions'])
        self.assertNotIn('# Degauss', tools_titles)

    def test_frontends_menu___before_first_render___derives_stock_indicator_from_active_frontends(self):
        for zaparoo, degauss, expected_stock in (
                ('false', 'false', 'true'),
                ('true', 'false', 'false'),
                ('false', 'true', 'false'),
                ('true', 'true', 'false'),
        ):
            with self.subTest(zaparoo=zaparoo, degauss=degauss):
                resolver, ui, _ = self._effect_resolver({
                    'zaparoo_frontend_active': zaparoo,
                    'degauss_frontend_active': degauss,
                    'stock_mister_ui_active': 'false' if expected_stock == 'true' else 'true',
                })
                drawer = Mock(spec=UiDialogDrawer)
                drawer.paint.return_value = Key.NONE
                factory = Mock()
                factory.create_ui_dialog_drawer.return_value = drawer
                data = deepcopy(self.model['items']['frontends_menu'])
                expand_type(data, self.model['base_types'])
                section = DialogSectionFactory(factory).create_ui_section(
                    'menu', data, _Interpolator(self.model['formatters'], ui, {'any_database_installed': lambda _condition: False}))

                initial_effects = section.process_key()

                drawer.start.assert_not_called()
                self.assertIsInstance(initial_effects, EffectChain)
                resolver.resolve_effect_chain(initial_effects.chain)
                self.assertEqual(expected_stock, ui.get_value('stock_mister_ui_active'))
                section.process_key()
                drawer.paint.assert_called_once()

    def test_stock_mister_ui_entry___when_zaparoo_frontend_is_on___switches_it_off_and_keeps_zaparoo_installed(self):
        app = self._execute_frontend_action('# Stock MiSTer UI', zaparoo_db='true', zaparoo='true')

        self.assertEqual('true', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual('false', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual([zaparoo_frontend_del_effect()], app.mister_ini_effects)

    def test_stock_mister_ui_entry___when_degauss_is_on___switches_it_off_and_disables_its_database(self):
        app = self._execute_frontend_action('# Stock MiSTer UI', degauss='true', degauss_db='true')

        self.assertEqual('true', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual('false', app.ui.get_value('degauss_frontend_active'))
        self.assertEqual('false', app.ui.get_value('degauss'))
        self.assertEqual([degauss_frontend_del_effect()], app.mister_ini_effects)

    def test_stock_mister_ui_entry___when_already_on___changes_nothing(self):
        app = self._execute_frontend_action('# Stock MiSTer UI')

        self.assertIsNone(app.last_confirm)
        self.assertEqual('true', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual([], app.mister_ini_effects)

    def test_zaparoo_frontend_entry___when_off_with_zaparoo_installed_and_all_artwork_selected___turns_on_after_the_firmware_warning(self):
        app = self._execute_frontend_action('# Zaparoo Frontend', zaparoo_db='true', zaparoo='false', confirm_action_title='Yes')

        self.assertEqual(1, len(app.confirms))
        self._assert_firmware_warning(app.confirms[0], 'Zaparoo', 'zaparoo/MiSTer_Zaparoo')
        self.assertEqual('true', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('false', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual([zaparoo_frontend_add_effect()], app.mister_ini_effects)

    def test_zaparoo_frontend_entry___when_turned_on_without_all_artwork_selected___offers_artwork_selection(self):
        app = self._execute_frontend_action('# Zaparoo Frontend', zaparoo_db='true', zaparoo='false', artwork_all='false', confirm_action_title='Yes')

        self.assertEqual('true', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual([zaparoo_frontend_add_effect()], app.mister_ini_effects)
        self.assertEqual(2, len(app.confirms))
        self._assert_artwork_offer(app.confirms[1], 'Zaparoo Frontend')

    def test_zaparoo_frontend_entry___when_zaparoo_core_gets_installed_without_all_artwork_selected___offers_artwork_selection_after_both_confirmations(self):
        app = self._execute_frontend_action('# Zaparoo Frontend', zaparoo_db='false', zaparoo='false', artwork_all='false', confirm_action_title=['Yes', 'Yes'])

        self.assertEqual([], app.messages)
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual('true', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual(3, len(app.confirms))
        self._assert_artwork_offer(app.confirms[2], 'Zaparoo Frontend')

    def test_zaparoo_frontend_entry___when_turned_off___does_not_offer_artwork_selection(self):
        app = self._execute_frontend_action('# Zaparoo Frontend', zaparoo_db='true', zaparoo='true', artwork_all='false')

        self.assertEqual('false', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual([], app.confirms)

    def test_zaparoo_frontend_entry___when_off_without_zaparoo___confirms_installing_zaparoo_core_after_the_firmware_warning_and_turns_on(self):
        app = self._execute_frontend_action('# Zaparoo Frontend', zaparoo_db='false', zaparoo='false', confirm_action_title=['Yes', 'Yes'])

        self.assertEqual([], app.messages)
        self.assertEqual(2, len(app.confirms))
        self._assert_firmware_warning(app.confirms[0], 'Zaparoo', 'zaparoo/MiSTer_Zaparoo')
        self._assert_zaparoo_core_confirmation(app.confirms[1])
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual('true', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('false', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual([zaparoo_frontend_add_effect()], app.mister_ini_effects)

    def test_zaparoo_frontend_entry___when_on___turns_off_and_keeps_zaparoo_installed(self):
        app = self._execute_frontend_action('# Zaparoo Frontend', zaparoo_db='true', zaparoo='true')

        self.assertEqual('false', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('true', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual([zaparoo_frontend_del_effect()], app.mister_ini_effects)

    def test_zaparoo_frontend_entry___when_degauss_is_on___switches_degauss_off(self):
        app = self._execute_frontend_action('# Zaparoo Frontend', zaparoo_db='true', zaparoo='false', degauss='true', degauss_db='true', confirm_action_title='Yes')

        self.assertEqual('true', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('false', app.ui.get_value('degauss_frontend_active'))
        self.assertEqual('false', app.ui.get_value('degauss'))
        self.assertEqual([degauss_frontend_del_effect(), zaparoo_frontend_add_effect()], app.mister_ini_effects)

    def test_degauss_entry___when_off_with_all_artwork_selected___turns_on_and_enables_its_database_after_the_firmware_warning(self):
        app = self._execute_frontend_action('# Degauss', degauss='false', degauss_db='false', confirm_action_title='Yes')

        self.assertEqual(1, len(app.confirms))
        self._assert_firmware_warning(app.confirms[0], 'Degauss', 'degauss/MiSTer_Degauss')
        self.assertEqual('true', app.ui.get_value('degauss_frontend_active'))
        self.assertEqual('true', app.ui.get_value('degauss'))
        self.assertEqual('false', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual([degauss_frontend_add_effect()], app.mister_ini_effects)

    def test_degauss_entry___when_turned_on_without_all_artwork_selected___offers_artwork_selection(self):
        app = self._execute_frontend_action('# Degauss', degauss='false', degauss_db='false', artwork_all='false', confirm_action_title='Yes')

        self.assertEqual('true', app.ui.get_value('degauss_frontend_active'))
        self.assertEqual([degauss_frontend_add_effect()], app.mister_ini_effects)
        self.assertEqual(2, len(app.confirms))
        self._assert_artwork_offer(app.confirms[1], 'Degauss')

    def test_degauss_entry___when_turned_off___does_not_offer_artwork_selection(self):
        app = self._execute_frontend_action('# Degauss', degauss='true', degauss_db='true', artwork_all='false')

        self.assertEqual('false', app.ui.get_value('degauss_frontend_active'))
        self.assertEqual([], app.confirms)

    def test_degauss_entry___when_on___turns_off_and_disables_its_database(self):
        app = self._execute_frontend_action('# Degauss', degauss='true', degauss_db='true')

        self.assertEqual('false', app.ui.get_value('degauss_frontend_active'))
        self.assertEqual('false', app.ui.get_value('degauss'))
        self.assertEqual('true', app.ui.get_value('stock_mister_ui_active'))
        self.assertEqual([degauss_frontend_del_effect()], app.mister_ini_effects)

    def test_degauss_entry___when_zaparoo_frontend_is_on___switches_it_off_but_keeps_zaparoo_installed(self):
        app = self._execute_frontend_action('# Degauss', degauss='false', degauss_db='false', zaparoo_db='true', zaparoo='true', confirm_action_title='Yes')

        self.assertEqual('true', app.ui.get_value('degauss_frontend_active'))
        self.assertEqual('true', app.ui.get_value('degauss'))
        self.assertEqual('false', app.ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('true', app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
        self.assertEqual([zaparoo_frontend_del_effect(), degauss_frontend_add_effect()], app.mister_ini_effects)

    def test_degauss_entry___uninstall___turns_off_and_immediately_removes_its_ini_entries(self):
        self._assert_frontend_uninstall('frontends_menu', '# Degauss', 'degauss', degauss_frontend_del_effect())

    def test_switching_frontends___without_all_artwork_selected___offers_artwork_and_returns_to_frontends(self):
        for title, zaparoo, degauss in (
                ('# Zaparoo Frontend', 'false', 'true'),
                ('# Degauss', 'true', 'false'),
        ):
            with self.subTest(frontend=title):
                app = self._execute_frontend_action(
                    title, zaparoo_db='true', zaparoo=zaparoo, degauss_db='true', degauss=degauss,
                    artwork_all='false', confirm_action_title=['Yes', 'No'],
                )

                self.assertEqual('true' if title == '# Zaparoo Frontend' else 'false', app.ui.get_value('zaparoo_frontend_active'))
                self.assertEqual('true' if title == '# Degauss' else 'false', app.ui.get_value('degauss_frontend_active'))
                self.assertEqual('false', app.ui.get_value('stock_mister_ui_active'))
                self.assertEqual(2, len(app.confirms))
                self._assert_artwork_offer(app.confirms[1], title.removeprefix('# '))

    def test_frontend_entries___when_a_confirmation_is_declined___leave_every_frontend_as_it_was(self):
        core, warning = 'Install Zaparoo Core?', 'WARNING'
        for title, values, answers, headers in (
                ('# Zaparoo Frontend', {'zaparoo_db': 'true'}, ['No'], [warning]),
                ('# Zaparoo Frontend', {'zaparoo_db': 'false'}, ['No'], [warning]),
                ('# Zaparoo Frontend', {'zaparoo_db': 'false'}, ['Yes', 'No'], [warning, core]),
                ('# Zaparoo Frontend', {'zaparoo_db': 'true', 'degauss_db': 'true', 'degauss': 'true'}, ['No'], [warning]),
                ('# Zaparoo Frontend', {'zaparoo_db': 'false', 'degauss_db': 'true', 'degauss': 'true'}, ['Yes', 'No'], [warning, core]),
                ('# Degauss', {}, ['No'], [warning]),
                ('# Degauss', {'zaparoo_db': 'true', 'zaparoo': 'true'}, ['No'], [warning]),
        ):
            with self.subTest(frontend=title, answers=answers, **values):
                app = self._execute_frontend_action(title, artwork_all='false', confirm_action_title=answers, **values)

                self.assertEqual(headers, [confirm['header'] for confirm in app.confirms])
                self.assertEqual([], app.mister_ini_effects)
                self.assertEqual(values.get('zaparoo', 'false'), app.ui.get_value('zaparoo_frontend_active'))
                self.assertEqual(values.get('degauss', 'false'), app.ui.get_value('degauss_frontend_active'))
                self.assertEqual(values.get('zaparoo_db', 'false'), app.ui.get_value('ZaparooProject/Zaparoo_MiSTer'))
                self.assertEqual(values.get('degauss_db', 'false'), app.ui.get_value('degauss'))
                self.assertEqual('true' if 'true' not in (values.get('zaparoo'), values.get('degauss')) else 'false',
                                 app.ui.get_value('stock_mister_ui_active'))

    def _assert_frontend_uninstall(self, menu, title, db_id, del_effect):
        action = self._entry(menu, title)['actions']['uninstall']
        success = action['chain'][0]['actions'][0]['fixed'][0]['on_success']
        other_variable = 'degauss_frontend_active' if del_effect['variable'] == 'zaparoo_frontend_active' else 'zaparoo_frontend_active'
        other_db = 'degauss' if db_id == 'ZaparooProject/Zaparoo_MiSTer' else 'ZaparooProject/Zaparoo_MiSTer'
        for frontend_active in ('false', 'true'):
            for other_active in ('false', 'true'):
                with self.subTest(frontend=frontend_active, other=other_active):
                    resolver, ui, ini_effects = self._effect_resolver({
                        db_id: 'true',
                        other_db: 'true',
                        del_effect['variable']: frontend_active,
                        other_variable: other_active,
                        'stock_mister_ui_active': 'true' if frontend_active == other_active == 'false' else 'false',
                    })

                    navigation = resolver.resolve_effect_chain(success)

                    self.assertEqual('back', navigation)
                    self.assertEqual('false', ui.get_value(db_id))
                    self.assertEqual('false', ui.get_value(del_effect['variable']))
                    self.assertEqual(other_active, ui.get_value(other_variable))
                    self.assertEqual('true', ui.get_value(other_db))
                    self.assertEqual('true' if other_active == 'false' else 'false', ui.get_value('stock_mister_ui_active'))
                    self.assertEqual([{**del_effect, 'immediate': True}], ini_effects)

    def _effect_resolver(self, initial_values):
        ui = UiContextStub()
        for key, value in initial_values.items():
            ui.set_value(key, value)
        ini_effects = []
        resolver = _EffectResolver(ui, {'variables': gather_variable_declarations(self.model)}, {
            'mister_ini_add': ini_effects.append,
            'mister_ini_del': ini_effects.append,
        })
        return resolver, ui, ini_effects

    def _mrext_action_chain(self):
        entry = next(entry for entry in self.model['items']['tools_and_scripts_menu']['entries'] if 'MiSTer Extensions' in entry['title'])
        return entry['actions']['ok']

    def _execute_zaparoo_database_action(self, zaparoo_db, zaparoo_frontend_active):
        return self._execute_tools_action(self._entry('tools_and_scripts_menu', '# Zaparoo')['actions']['ok'], {
            'ZaparooProject/Zaparoo_MiSTer': zaparoo_db,
            'zaparoo_frontend_active': zaparoo_frontend_active,
        })

    def _execute_frontend_action(self, title, zaparoo_db='false', zaparoo='false', degauss_db='false', degauss='false',
                                 artwork_all='true', confirm_action_title=None):
        return self._execute_tools_action(self._entry('frontends_menu', title)['actions']['ok'], {
            'ZaparooProject/Zaparoo_MiSTer': zaparoo_db,
            'zaparoo_frontend_active': zaparoo,
            'degauss': degauss_db,
            'degauss_frontend_active': degauss,
            'stock_mister_ui_active': 'false' if 'true' in (zaparoo, degauss) else 'true',
            'chipster6502_artwork_dbs_general_selector': artwork_all,
        }, confirm_action_title, entrypoint='frontends_menu', initial_history=['main_menu_login'])

    def _assert_firmware_warning(self, prompt, fork_owner, main):
        self.assertEqual('WARNING', prompt['header'])
        self.assertEqual('red', prompt['alert_level'])
        self.assertEqual('No', prompt['preselected_action'])
        self.assertEqual([
            f'Your MiSTer firmware will be replaced by a fork managed by {fork_owner}.',
            'Switching back to Stock MiSTer UI restores the official firmware.',
            ' ',
            f'Saving sets main={main} in MiSTer.ini.',
        ], prompt['text'])
        self.assertEqual(['Yes', 'No'], [action['title'] for action in prompt['actions']])

    def _assert_zaparoo_core_confirmation(self, prompt):
        self.assertEqual('Install Zaparoo Core?', prompt['header'])
        self.assertNotIn('alert_level', prompt)
        self.assertEqual('Yes', prompt['preselected_action'])
        self.assertEqual([
            'Zaparoo Frontend requires Zaparoo Core, it will be installed too.',
            ' ',
            'Maintainer: wizzo',
        ], prompt['text'])
        self.assertEqual(['Yes', 'No'], [action['title'] for action in prompt['actions']])

    def _assert_artwork_offer(self, prompt, tool_name):
        self.assertEqual('Enable Game Artwork DBs?', prompt['header'])
        self.assertEqual('Yes', prompt['preselected_action'])
        self.assertEqual(f'{tool_name} uses Game Artwork DBs to display box art and screenshots.', prompt['text'][0])
        self.assertEqual(
            [{'type': 'navigate', 'target': 'game_artwork_db_menu'}],
            next(action for action in prompt['actions'] if action['title'] == 'Yes')['fixed'],
        )
        self.assertEqual(
            [{'type': 'navigate', 'target': 'back'}],
            next(action for action in prompt['actions'] if action['title'] == 'No')['fixed'],
        )

    def _jt_private_releases_action_chain(self):
        return self.model['items']['jtcores_menu']['entries'][1]['actions']['ok']

    def _execute_jt_private_releases_action(self, download_beta_cores, jtcores_private_releases_auto='false', retroaccount_jtbeta_benefit_active='false'):
        return self._execute_tools_action(self._jt_private_releases_action_chain(), {
            'download_beta_cores': download_beta_cores,
            'jtcores_private_releases_auto': jtcores_private_releases_auto,
            'retroaccount_jtbeta_benefit_active': retroaccount_jtbeta_benefit_active,
        }, entrypoint='jtcores_menu')

    def _execute_tools_mrext_action(
            self,
            mrext_value,
            zaparoo_value,
            confirm_action_title=None,
            zaparoo_frontend_active='false',
    ):
        return self._execute_tools_action(self._mrext_action_chain(), {
            'mrext/all': mrext_value,
            'ZaparooProject/Zaparoo_MiSTer': zaparoo_value,
            'zaparoo_frontend_active': zaparoo_frontend_active,
        }, confirm_action_title)

    def _execute_tools_action(self, action_chain, initial_values, confirm_action_title=None, entrypoint='tools_and_scripts_menu', initial_history=None):
        app = ToolsMenuActionApplication(
            action_chain,
            initial_values,
            confirm_action_title,
        )
        execute_ui_engine(entrypoint, self.model, app, RuntimeStub(), initial_history=initial_history)
        return app

    def _mirror_action_chain(self):
        return self._entry('system_options_menu', '# Mirror')['actions']['ok']

    def _execute_mirror_action(self, mirror_value, confirm_action_title=None):
        return self._execute_tools_action(
            self._mirror_action_chain(),
            {'mirror': mirror_value},
            confirm_action_title,
            entrypoint='system_options_menu',
        )

    def test_mirror_entry___when_mirror_is_off___asks_to_confirm_the_experimental_mirror(self):
        app = self._execute_mirror_action('off')

        self.assertEqual('EXPERIMENTAL MIRROR', app.last_confirm['header'])
        self.assertEqual('off', app.ui.get_value('mirror'))

    def test_mirror_entry___when_mirror_is_not_configured_anywhere___asks_to_confirm_the_experimental_mirror(self):
        app = self._execute_mirror_action('')

        self.assertEqual('EXPERIMENTAL MIRROR', app.last_confirm['header'])
        self.assertEqual('', app.ui.get_value('mirror'))

    def test_mirror_entry___when_mirror_is_not_configured_anywhere_and_confirmed___activates_the_experimental_mirror(self):
        app = self._execute_mirror_action('', confirm_action_title='Yes')

        self.assertEqual('andi_br', app.ui.get_value('mirror'))

    def test_mirror_entry___when_mirror_is_set_through_a_mirror_file___asks_to_confirm_the_experimental_mirror(self):
        app = self._execute_mirror_action(MIRROR_MYSTICAL_REALM_ORG)

        self.assertEqual('EXPERIMENTAL MIRROR', app.last_confirm['header'])
        self.assertEqual(MIRROR_MYSTICAL_REALM_ORG, app.ui.get_value('mirror'))

    def test_mirror_entry___when_the_experimental_mirror_is_active___deactivates_it_without_asking(self):
        app = self._execute_mirror_action(MIRROR_ANDI_BR)

        self.assertIsNone(app.last_confirm)
        self.assertEqual('off', app.ui.get_value('mirror'))

    def test_retroaccount_device_verification_result___attaches_chip_id_before_displaying_message(self):
        screen = self.model['items']['retroaccount_device_verification_result']

        self.assertEqual('message', screen['ui'])
        self.assertEqual('Link FPGA ID', screen['header'])
        self.assertEqual([
            '{retroaccount_device_verification_message}',
            '{retroaccount_verified_chip_id_message}',
        ], screen['text'])
        self.assertEqual([{'type': 'retroaccount_attach_chip_id_to_device'}], screen['on_idle'])

    def test_retroaccount_device_verification_status___displays_message_without_attaching_again(self):
        screen = self.model['items']['retroaccount_device_verification_status']

        self.assertEqual('message', screen['ui'])
        self.assertEqual('Link FPGA ID', screen['header'])
        self.assertEqual([
            '{retroaccount_device_verification_message}',
            '{retroaccount_verified_chip_id_message}',
        ], screen['text'])
        self.assertNotIn('on_idle', screen)

    def test_all_nodes_are_correct(self):
        nodes = [ensure_node_is_correct(n) for n in gather_all_nodes(self.model)]
        self.assertGreaterEqual(len(nodes), 5)

    def test_mister_ini_edits___all_parse_and_reference_declared_variables(self):
        declared_variables = set(gather_variable_declarations(self.model))

        adds = []
        for effect in gather_effects_by_type(self.model, 'mister_ini_add'):
            spec = parse_mister_ini_add(effect)
            self.assertIn(spec.variable, declared_variables, spec.variable)
            adds.append(spec)

        dels = []
        for effect in gather_effects_by_type(self.model, 'mister_ini_del'):
            spec = parse_mister_ini_del(effect)
            self.assertIn(spec.variable, declared_variables, spec.variable)
            dels.append(spec)

        # RetroAchievements is add-only (no del); the frontends and the MultiDatabases
        # that document MiSTer.ini sections have adds, only the frontends have dels.
        frontend_variables = {'zaparoo_frontend_active', 'degauss_frontend_active'}
        multidb_ini_variables = {
            'MultiDatabases/3s-arm',
            'MultiDatabases/duke3d',
            'MultiDatabases/maldita-castilla',
            'MultiDatabases/mister-dvd',
            'MultiDatabases/mister-quake',
            'MultiDatabases/nblood',
            'MultiDatabases/physical-disc',
            'MultiDatabases/sonic-mania',
        }
        self.assertEqual(
            {'theypsilon/RetroAchievementsDB_MiSTer'} | frontend_variables | multidb_ini_variables,
            {spec.variable for spec in adds},
        )
        self.assertEqual(frontend_variables, {spec.variable for spec in dels})

        # Every site that activates a feature fires its add; every site that
        # deactivates a frontend fires its del. RA fires from its "ok" and "toggle"
        # chains. Activating a frontend first switches the other one off, so its add
        # sits in both branches of that condition and is collected twice per site:
        # Zaparoo Frontend activates from its toggle and from the "requires Zaparoo
        # Core" message, Degauss from its toggle only. Each frontend's del fires from its own
        # toggle-off plus once per activation site of the other frontend; Zaparoo's
        # also fires when its DB is switched off in Tools & Scripts. The Stock MiSTer UI
        # entry switches both off through nested conditions, so Zaparoo's del sits in
        # the outer one once and Degauss's in the inner one, collected twice. Each
        # MultiDatabase fires its add from its enable message only (pruning at save
        # time covers the disable path).
        self.assertEqual(2, len([s for s in adds if s.variable == 'theypsilon/RetroAchievementsDB_MiSTer']))
        self.assertEqual(2 * 2, len([s for s in adds if s.variable == 'zaparoo_frontend_active']))
        self.assertEqual(1 * 2, len([s for s in adds if s.variable == 'degauss_frontend_active']))
        for variable in multidb_ini_variables:
            self.assertEqual(1, len([s for s in adds if s.variable == variable]), variable)
        self.assertEqual(1 + 1 + 1 + 1, len([s for s in dels if s.variable == 'zaparoo_frontend_active']))
        self.assertEqual(1 + 2 + 2, len([s for s in dels if s.variable == 'degauss_frontend_active']))

        for spec in [s for s in adds if s.variable == 'theypsilon/RetroAchievementsDB_MiSTer']:
            self.assertEqual({'RA_*': {'main': 'MiSTer_RA'}}, spec.target)
        for spec in [s for s in adds if s.variable == 'zaparoo_frontend_active']:
            self.assertEqual({'mister': {'main': 'zaparoo/MiSTer_Zaparoo'}}, spec.target)
        for spec in [s for s in adds if s.variable == 'degauss_frontend_active']:
            self.assertEqual({'mister': {'main': 'degauss/MiSTer_Degauss'}}, spec.target)
        for spec in [s for s in dels if s.variable == 'zaparoo_frontend_active']:
            self.assertEqual(
                {'mister': {'main': 'zaparoo/MiSTer_Zaparoo'}, 'menu': {'main': 'zaparoo/MiSTer_Zaparoo'}},
                spec.target,
            )
        for spec in [s for s in dels if s.variable == 'degauss_frontend_active']:
            self.assertEqual(
                {'mister': {'main': 'degauss/MiSTer_Degauss'}, 'menu': {'main': 'degauss/MiSTer_Degauss'}},
                spec.target,
            )

        # MultiDatabase targets are identical at both firing sites.
        targets = {}
        for spec in adds:
            if spec.variable in multidb_ini_variables:
                targets.setdefault(spec.variable, set()).add(str(spec.target))
        for variable in multidb_ini_variables:
            self.assertEqual(1, len(targets[variable]), variable)

    def test_all_db_variables_have_boolean_values(self):
        db_variables = gather_variable_declarations(self.model, "db")
        self.assertGreaterEqual(len(db_variables), 5)

        values = set()
        for variable, description in db_variables.items():
            values.add(description['default'])
            self.assertEqual(2, len(description['values']), variable)
            for v in description['values']:
                values.add(v)

        self.assertEqual({'true', 'false'}, values)

    def test_effect_chains___have_no_unreachable_effects_after_terminal_effects(self):
        # ui_engine.resolve_effect_chain returns at the first 'ui', 'condition', or
        # 'navigate' effect, so anything after one of those in a chain never runs.
        violations = _chain_violations(self.model)

        self.assertEqual([], violations)

    def test_advisories___have_unique_ids_in_lower_snake_case(self):
        ids = [advisory['id'] for advisory in _ADVISORIES]

        self.assertEqual(len(ids), len(set(ids)))
        for advisory_id in ids:
            self.assertRegex(advisory_id, r'^[a-z][a-z0-9]*(_[a-z0-9]+)*$')

    def test_advisories___each_have_an_if(self):
        self.assertEqual([], [advisory['id'] for advisory in _ADVISORIES if 'if' not in advisory])

    def test_advisories_item___is_the_section_of_the_advisories_that_are_declared(self):
        item = self.model['items']['advisories']

        self.assertEqual(_advisories_section(_ADVISORIES), item)
        self.assertEqual('advisories', item['ui'])
        self.assertEqual([_declaration(advisory) for advisory in _ADVISORIES], [_declaration(entry) for entry in item['entries']])

    def test_advisories_section___declares_the_variable_its_screens_tell_how_a_turn_ended_through(self):
        section = _advisories_section(({'id': 'some_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: [_message(done)]},))

        self.assertEqual({'advisory_turn': {'default': 'open', 'values': ['open', 'done', 'later']}}, section['variables'])

    def test_advisories_section___names_as_its_turn_variable_the_one_it_declares_and_that_its_chains_set(self):
        chains = {}

        section = _advisories_section(({'id': 'some_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: chains.update(done=done, later=later) or [_message(done)]},))
        starts_open = section['entries'][0]['effects'][0]

        self.assertEqual([section['turn_variable']], list(section['variables']))
        self.assertEqual(
            [section['turn_variable']] * 3,
            [starts_open['target'], chains['done'][0]['target'], chains['later'][0]['target']],
        )

    def test_advisories_section___hands_every_screen_the_three_chains_its_turn_can_end_with(self):
        chains = {}

        _advisories_section(({'id': 'some_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: chains.update(done=done, again=again, later=later) or []},))

        self.assertEqual({
            'done': [_turn_gets('done'), _BACK],
            'again': [_BACK],
            'later': [_turn_gets('later'), _BACK],
        }, chains)

    def test_advisories_section___gives_an_advisory_the_turn_its_screen_builds_which_starts_open_and_keeps_its_condition_out_of_it(self):
        condition = {'type': 'some_kind_of_condition', 'about': 'it'}

        section = _advisories_section(({'id': 'some_advisory', 'if': condition, 'screen': lambda done, again, later: [{'type': 'some_effect'}, _message(done)]},))

        self.assertEqual([
            {'id': 'some_advisory', 'if': condition, 'effects': [_turn_gets('open'), {'type': 'some_effect'}, _with_the_last_line(_message([_turn_gets('done'), _BACK]))]},
        ], section['entries'])

    def test_advisories_section___ends_the_text_of_the_screen_a_turn_opens_telling_where_notifications_like_it_are_turned_off(self):
        section = _advisories_section(({'id': 'some_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: [_message(done)]},))

        self.assertEqual(
            ['Its text.', ' ', 'Notifications like this can be turned Off in the Notifications menu of System Options.'],
            section['entries'][0]['effects'][1]['text'],
        )

    def test_advisories_section___leaves_as_they_are_the_screens_a_button_opens_and_the_screens_without_a_text(self):
        asks = {'ui': 'confirm', 'header': 'Some advisory', 'text': ['Its text.'], 'actions': [
            {'title': 'Do it', 'type': 'fixed', 'fixed': [_message([_BACK]) | {'header': 'Its result'}]},
        ]}
        does = {'ui': 'some_screen_without_a_text', 'on_success': [_BACK]}

        section = _advisories_section((
            {'id': 'some_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: [{'type': 'some_effect'}, asks]},
            {'id': 'another_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: [does]},
        ))

        self.assertEqual(
            [[_turn_gets('open'), {'type': 'some_effect'}, _with_the_last_line(asks)], [_turn_gets('open'), does]],
            [entry['effects'] for entry in section['entries']],
        )
        self.assertEqual(['Its text.'], asks['actions'][0]['fixed'][0]['text'])

    def test_advisories_section___leaves_the_screen_an_advisory_declares_as_it_was(self):
        screen = _message([_BACK])

        _advisories_section(({'id': 'some_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: [screen]},))

        self.assertEqual(['Its text.'], screen['text'])

    def test_advisories_section___for_several_advisories___has_their_entries_in_the_order_they_are_declared(self):
        section = _advisories_section((
            {'id': 'some_advisory', 'if': _SOME_CONDITION, 'screen': lambda done, again, later: [_message(done) | {'header': 'Some'}]},
            {'id': 'another_advisory', 'if': {'type': 'another_kind_of_condition'}, 'screen': lambda done, again, later: [_message(later) | {'header': 'Another'}]},
        ))

        self.assertEqual(
            [{'id': 'some_advisory', 'if': _SOME_CONDITION}, {'id': 'another_advisory', 'if': {'type': 'another_kind_of_condition'}}],
            [_declaration(entry) for entry in section['entries']],
        )
        self.assertEqual(['Some', 'Another'], [entry['effects'][1]['header'] for entry in section['entries']])

    def test_advisories_section___without_advisories___declares_nothing(self):
        self.assertEqual({'ui': 'advisories'}, _advisories_section(()))

    def test_settings_screen_model___once_every_advisory_gets_retired___is_still_correct(self):
        model = settings_screen_model()
        model['items']['advisories'] = _advisories_section(())

        self.assertEqual(gather_target_variables(model), set(gather_variable_declarations(model)))
        self.assertGreaterEqual(len([ensure_node_is_correct(n) for n in gather_all_nodes(model)]), 5)
        json.dumps(model)

    def test_advisory_turns___are_told_about_only_by_the_item_of_the_advisories(self):
        # The chains that end a turn go back once, which reaches the section only from the screens that the turn opens on top of it.
        model = settings_screen_model()
        del model['items']['advisories']

        self.assertNotIn('advisory_turn', json.dumps(model))

    def test_advisories___can_always_be_closed_for_good(self):
        for advisory in _ADVISORIES:
            self.assertIn('done', _ways_out(advisory), advisory['id'])

    def test_advisories_asking_for_a_decision___can_be_left_for_later(self):
        for advisory in _ADVISORIES:
            if not _asks_for_a_decision(advisory):
                continue

            self.assertIn('later', _ways_out(advisory), advisory['id'])

    def test_advisories___always_open_a_screen_before_their_turn_ends(self):
        # Their section paints nothing: a turn without a screen would end unseen, or never stop for a key.
        for advisory in _ADVISORIES:
            turn = advisory['screen'](**{way_out: [{'type': way_out}] for way_out in ('done', 'again', 'later')})

            self.assertTrue(_always_opens_a_screen(turn), advisory['id'])

    def test_always_opens_a_screen___tells_the_turns_that_stop_for_a_key_whatever_happens(self):
        done, again, screen = {'type': 'done'}, {'type': 'again'}, _message([{'type': 'again'}])

        for turn, expected in (
                ([screen], True),
                ([{'type': 'some_effect'}, screen, again], True),
                ([{'type': 'navigate', 'target': 'some_menu'}], True),
                ([{'type': 'condition', 'variable': 'some', 'true': [screen], 'false': [{'type': 'some_effect'}, screen]}], True),
                ([], False),
                ([{'type': 'some_effect'}], False),
                ([done], False),
                ([{'type': 'some_effect'}, again], False),
                ([{'type': 'later'}], False),
                ([{'type': 'navigate', 'target': 'back'}], False),
                ([{'type': 'navigate', 'target': 'exit_and_run'}], False),
                ([{'type': 'condition', 'variable': 'some', 'true': [screen], 'false': [done]}], False),
                ([{'type': 'condition', 'variable': 'some', 'true': [screen], 'false': [{'type': 'some_effect'}]}], False),
        ):
            with self.subTest(turn=turn):
                self.assertEqual(expected, _always_opens_a_screen(turn))

    def test_news___have_as_id_the_day_they_come_out_followed_by_their_number_of_that_day_each_one_above_the_one_before(self):
        self.assertEqual([], _news_id_problems([news['id'] for news in _NEWS]))

    def test_news_id_problems___finds_nothing_in_ids_that_are_a_day_and_a_number_from_01_to_99_each_one_above_the_one_before(self):
        for ids in (
                [],
                [2026121001],
                [2026121001, 2026121002, 2026121099],
                [2026123199, 2027010101],
                [2028022901, 2028030101],
        ):
            with self.subTest(ids=ids):
                self.assertEqual([], _news_id_problems(ids))

    def test_news_id_problems___finds_the_ids_that_would_break_the_order_the_store_counts_on(self):
        for ids, problems in (
                ([2026121000], ['2026121000 has the number that a store starts from, which no news takes']),
                ([20261210], ['20261210 does not start with a day']),
                ([202612100001], ['202612100001 does not start with a day']),
                ([2026133001], ['2026133001 does not start with a day']),
                ([2027022901], ['2027022901 does not start with a day']),
                ([0], ['0 does not start with a day']),
                ([-2026121001], ['-2026121001 does not start with a day']),
                (['2026121001'], ["'2026121001' is not an int"]),
                ([2026121001.0], ['2026121001.0 is not an int']),
                ([True], ['True is not an int']),
                ([2026121001, 2026121001], ['2026121001 is not above 2026121001, the one before']),
                ([2026121002, 2026121001], ['2026121001 is not above 2026121002, the one before']),
                ([2026121101, 2026121099], ['2026121099 is not above 2026121101, the one before']),
                ([2026121001, 2026121000, 2026121002], ['2026121000 has the number that a store starts from, which no news takes', '2026121000 is not above 2026121001, the one before']),
        ):
            with self.subTest(ids=ids):
                self.assertEqual(problems, _news_id_problems(ids))

    def test_news_id_problems___takes_as_the_ids_of_a_day_the_ones_that_a_store_made_that_day_has_not_seen(self):
        for day in (datetime.date(2026, 12, 10), datetime.date(2026, 12, 31), datetime.date(2027, 1, 1), datetime.date(2028, 2, 29)):
            with self.subTest(day=day):
                start = news_seen_before(day)

                self.assertEqual([], _news_id_problems([start + 1, start + 99]))
                self.assertEqual(1, len(_news_id_problems([start])))

    def test_news___always_open_a_screen(self):
        # Their section paints nothing: a news without a screen would count as seen without having been on screen.
        for news in _NEWS:
            self.assertTrue(_always_opens_a_screen(news['screen'](done=[{'type': 'done'}])), news['id'])

    def test_news_item___is_the_section_of_the_news_that_are_declared(self):
        item = self.model['items']['news']

        self.assertEqual(_news_section(_NEWS), item)
        self.assertEqual('news', item['ui'])
        self.assertEqual([news['id'] for news in _NEWS], [entry['id'] for entry in item.get('entries', ())])

    def test_news_section___without_news___declares_nothing(self):
        self.assertEqual({'ui': 'news'}, _news_section(()))

    def test_news_section___gives_each_news_the_effects_its_screen_builds_which_get_a_chain_that_goes_back_to_end_with(self):
        section = _news_section((
            {'id': 2026121001, 'screen': lambda done: [{'type': 'some_effect'}, _news_message(done)]},
            {'id': 2026121002, 'screen': lambda done: [_news_message([{'type': 'another_effect'}, *done])]},
        ))

        self.assertEqual({'ui': 'news', 'entries': [
            {'id': 2026121001, 'effects': [{'type': 'some_effect'}, _with_the_last_line(_news_message([_BACK]))]},
            {'id': 2026121002, 'effects': [_with_the_last_line(_news_message([{'type': 'another_effect'}, _BACK]))]},
        ]}, section)

    def test_news_section___ends_the_text_of_the_screen_a_news_opens_telling_where_notifications_like_it_are_turned_off(self):
        section = _news_section(({'id': 2026121001, 'screen': lambda done: [_news_message(done)]},))

        self.assertEqual(
            ['Its text.', ' ', 'Notifications like this can be turned Off in the Notifications menu of System Options.'],
            section['entries'][0]['effects'][0]['text'],
        )

    def test_news_section___declares_no_variable_and_nothing_the_advisories_use(self):
        section = _news_section(({'id': 2026121001, 'screen': lambda done: [_news_message(done)]},))

        self.assertEqual({'ui', 'entries'}, set(section))
        self.assertNotIn('advisor', json.dumps(section))

    def test_settings_screen_model___once_it_declares_news___is_still_correct(self):
        model = settings_screen_model()
        model['items']['news'] = _news_section((
            {'id': 2026121001, 'screen': lambda done: [_news_message(done)]},
            {'id': 2026121002, 'screen': lambda done: [{'ui': 'confirm', 'header': 'Some other news', 'text': ['Its text.'], 'actions': [
                {'title': 'Show me', 'type': 'fixed', 'fixed': [{'type': 'navigate', 'target': 'notifications_menu'}]},
                {'title': 'Ok', 'type': 'fixed', 'fixed': done},
            ]}]},
        ))

        self.assertEqual(gather_target_variables(model), set(gather_variable_declarations(model)))
        self.assertGreaterEqual(len([ensure_node_is_correct(n) for n in gather_all_nodes(model)]), 5)
        self.assertEqual([], _chain_violations(model))
        self.assertLessEqual(gather_navigate_targets(model), set(gather_section_names(model)) | set(special_navigate_targets()))
        json.dumps(model)

    def test_conditions___name_their_kind_in_their_type(self):
        conditions = gather_conditions(self.model)

        self.assertGreaterEqual(len(conditions), 5)
        for condition in conditions:
            self.assertIsInstance(condition, dict, condition)
            self.assertIsInstance(condition.get('type'), str, condition)

    def test_conditions___include_the_ones_of_the_advisories_and_of_the_actions_of_the_menus(self):
        conditions = gather_conditions(self.model)

        for advisory in _ADVISORIES:
            self.assertIn(advisory['if'], conditions, advisory['id'])
        self.assertIn(self._entry('game_manuals_en_db_menu', '# 3DO')['actions']['uninstall']['if'], conditions)

    def test_kinds_of_condition___share_no_name_with_the_types_of_the_rest_of_the_model(self):
        # The types of the nodes of the model get expanded through its base types, which a condition must not go through.
        kinds = {condition['type'] for condition in gather_conditions(self.model)}
        types = {node['type'] for node in gather_all_nodes(self.model) if 'type' in node} | set(self.model['base_types'])

        self.assertGreaterEqual(len(kinds), 1)
        self.assertEqual(set(), kinds & types)

    def test_uninstall_actions___hold_while_any_of_the_databases_they_uninstall_is_installed(self):
        checked = 0
        for item in self.model['items'].values():
            for entry in item.get('entries', ()):
                for action in entry.get('actions', {}).values():
                    if not isinstance(action, dict):
                        continue

                    uninstalls = [node for node in _nodes_in(action['chain']) if node.get('ui') == 'uninstall_db']
                    self.assertEqual(1, len(uninstalls), action)
                    self.assertEqual({'type': 'any_database_installed', 'db_ids': uninstalls[0]['db_ids']}, action['if'])
                    checked += 1

        self.assertGreaterEqual(checked, 200)

    def test_advisories_about_databases___are_not_about_databases_that_transitions_remove_without_asking(self):
        # The transition service takes these out of the Downloader INI and store before the
        # Settings Screen opens, which would leave such an advisory with nothing to offer.
        removed_without_asking = {db_id.lower() for db_id in removed_db_ids()}
        database_conditions = [advisory['if'] for advisory in _ADVISORIES if advisory['if']['type'] in ('any_database_installed', 'any_database_configured_or_installed')]

        for condition in database_conditions:
            for db_id in condition['db_ids']:
                self.assertNotIn(db_id.lower(), removed_without_asking)

    def test_dinierto_gba_borders_removed_advisory___offers_uninstalling_the_database_it_is_shown_for_which_is_out_of_the_catalog(self):
        advisory = next(advisory for advisory in _ADVISORIES if advisory['id'] == 'dinierto_gba_borders_removed')
        entry = next(entry for entry in self.model['items']['advisories']['entries'] if entry['id'] == 'dinierto_gba_borders_removed')
        _starts_open, screen = entry['effects']
        uninstall, keep, decide_later = screen['actions']

        self.assertEqual({'type': 'any_database_configured_or_installed', 'db_ids': ['Dinierto/MiSTer-GBA-Borders']}, advisory['if'])
        self.assertEqual(advisory['if'], entry['if'])
        self.assertEqual('GBA Borders database removed', screen['header'])
        self.assertEqual('Uninstall', screen['preselected_action'])
        self.assertEqual(['Uninstall', 'Keep', 'Decide later'], [uninstall['title'], keep['title'], decide_later['title']])
        self.assertEqual('uninstall_db', uninstall['fixed'][0]['ui'])
        self.assertEqual(advisory['if']['db_ids'], uninstall['fixed'][0]['db_ids'])
        # Uninstalling takes away the reason for the advisory, so either way the section asks its "if" once more.
        self.assertEqual(([_BACK], [_BACK]), (uninstall['fixed'][0]['on_success'], uninstall['fixed'][0]['on_failure']))
        self.assertEqual([_turn_gets('done'), _BACK], keep['fixed'])
        self.assertEqual([_turn_gets('later'), _BACK], decide_later['fixed'])
        self.assertNotIn('dinierto/mister-gba-borders', {db_id.lower() for db_id in all_dbs('').databases_by_ids()})


_BACK = {'type': 'navigate', 'target': 'back'}


def _news_message(effects):
    return {'ui': 'message', 'header': 'Some news', 'text': ['Its text.'], 'effects': effects}


def _news_id_problems(ids):
    problems = []
    previous = None
    for news_id in ids:
        if type(news_id) is not int:
            problems.append(f'{news_id!r} is not an int')
            continue

        day, number = divmod(news_id, 100)
        try:
            datetime.date(day // 10000, day // 100 % 100, day % 100)
        except ValueError:
            problems.append(f'{news_id} does not start with a day')
            continue

        if number == 0:
            problems.append(f'{news_id} has the number that a store starts from, which no news takes')
        if previous is not None and news_id <= previous:
            problems.append(f'{news_id} is not above {previous}, the one before')
        previous = news_id

    return problems


_SOME_CONDITION = {'type': 'some_kind_of_condition'}


_NOTIFICATION_KIND_TITLES = ('# Advisories', '# News')


def _turn_gets(how):
    return {'type': 'set_variable', 'target': 'advisory_turn', 'value': how}


def _declaration(advisory):
    return {key: value for key, value in advisory.items() if key in ('id', 'if')}


def _message(effects):
    return {'ui': 'message', 'header': 'Some advisory', 'text': ['Its text.'], 'effects': effects}


def _with_the_last_line(screen):
    return {**screen, 'text': [*screen['text'], ' ', _NOTIFICATIONS_LAST_LINE]}


def _nodes_in(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _nodes_in(value)
    elif isinstance(node, (list, tuple)):
        for value in node:
            yield from _nodes_in(value)


def _turn_chains(advisory):
    turn = advisory['screen'](**{way_out: [{'type': way_out}] for way_out in ('done', 'again', 'later')})
    return [chain for _location, chain in gather_effect_chains({'items': {'turn': {'effects': turn}}})]


def _ways_out(advisory):
    return {effect['type'] for chain in _turn_chains(advisory) for effect in chain if effect.get('type') in ('done', 'again', 'later')}


def _always_opens_a_screen(chain):
    for effect in chain:
        if 'ui' in effect:
            return True
        if effect.get('type') == 'navigate':
            return effect['target'] not in special_navigate_targets()
        if effect.get('type') == 'condition':
            return all(_always_opens_a_screen(branch) for branch in effect.values() if isinstance(branch, list))
        if effect.get('type') in ('done', 'again', 'later'):
            return False

    return False


def _asks_for_a_decision(advisory):
    return any(
        len(effect.get('actions', [])) > 1 or len(effect.get('entries', [])) > 0
        for chain in _turn_chains(advisory)
        for effect in chain
        if 'ui' in effect
    )


def _maintainer_line_index(text):
    for index, line in enumerate(text):
        if isinstance(line, str) and line.startswith('Maintainer: '):
            return index
    return None


def _lines_naming(maintainer, text):
    # A repository path like "chipster6502/MiSTer_monitor" is a pointer, not a credit,
    # so the owner prefix there does not count as naming the maintainer.
    return [line for line in text if maintainer in line.replace(f'{maintainer}/', '')]


def _entry_confirms(entry):
    confirms = []

    def walk(node):
        if isinstance(node, dict):
            # The Game Artwork DBs offer credits the artwork maintainer, not the entry's,
            # and the frontends' firmware warning credits no one.
            if node.get('ui') == 'confirm' and node.get('header') != 'Enable Game Artwork DBs?' \
                    and not node.get('text', [''])[0].startswith('Your MiSTer firmware will be replaced by a fork managed by '):
                confirms.append(node)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(entry.get('actions', {}).get('ok', []))
    return confirms


def _chain_violations(model):
    violations = []
    for location, chain in gather_effect_chains(model):
        for index, effect in enumerate(chain[:-1]):
            if is_terminal_effect(effect):
                violations.append(f'{location}[{index}]')
    return violations


def _navigate_targets(node):
    if isinstance(node, list):
        result = set()
        for item in node:
            result.update(_navigate_targets(item))
        return result

    if not isinstance(node, dict):
        return set()

    result = {node['target']} if node.get('type') == 'navigate' else set()
    for value in node.values():
        result.update(_navigate_targets(value))
    return result


class TestGatherEffectChains(unittest.TestCase):
    """Pins the checker itself: it must catch unreachable effects wherever chains live."""

    def test_condition_in_the_middle_of_a_chain___is_flagged(self):
        violations = _chain_violations(self._model_with_chain([
            {'type': 'condition', 'variable': 'v', 'true': [], 'false': []},
            {'type': 'set_variable', 'target': 'v', 'value': 'true'},
        ]))

        self.assertEqual(['model.items.menu.entries[0].actions.ok[0]'], violations)

    def test_navigate_in_the_middle_of_a_chain___is_flagged(self):
        violations = _chain_violations(self._model_with_chain([
            {'type': 'navigate', 'target': 'back'},
            {'type': 'set_variable', 'target': 'v', 'value': 'true'},
        ]))

        self.assertEqual(1, len(violations))

    def test_ui_effect_in_the_middle_of_a_chain___is_flagged(self):
        violations = _chain_violations(self._model_with_chain([
            {'ui': 'message', 'text': ['hi']},
            {'type': 'set_variable', 'target': 'v', 'value': 'true'},
        ]))

        self.assertEqual(1, len(violations))

    def test_terminal_effect_as_last_element___is_not_flagged(self):
        violations = _chain_violations(self._model_with_chain([
            {'type': 'set_variable', 'target': 'v', 'value': 'true'},
            {'type': 'navigate', 'target': 'back'},
        ]))

        self.assertEqual([], violations)

    def test_chain_without_terminal_effects___is_not_flagged(self):
        violations = _chain_violations(self._model_with_chain([
            {'type': 'set_variable', 'target': 'v', 'value': 'true'},
            {'type': 'rotate_variable', 'target': 'v'},
        ]))

        self.assertEqual([], violations)

    def test_violation_inside_a_condition_branch___is_flagged(self):
        violations = _chain_violations(self._model_with_chain([
            {'type': 'condition', 'variable': 'v', 'true': [
                {'type': 'navigate', 'target': 'back'},
                {'type': 'set_variable', 'target': 'v', 'value': 'true'},
            ], 'false': []},
        ]))

        self.assertEqual(['model.items.menu.entries[0].actions.ok[0].true[0]'], violations)

    def test_violation_inside_a_fixed_action___is_flagged(self):
        violations = _chain_violations({'items': {'menu': {'entries': [{
            'ui': 'confirm',
            'actions': [
                {'title': 'Yes', 'type': 'fixed', 'fixed': [
                    {'type': 'condition', 'variable': 'v', 'true': [], 'false': []},
                    {'type': 'navigate', 'target': 'back'},
                ]},
            ],
        }]}}})

        self.assertEqual(['model.items.menu.entries[0].actions[0].fixed[0]'], violations)

    def test_violation_in_on_idle___is_flagged(self):
        violations = _chain_violations({'items': {'menu': {
            'entries': [],
            'on_idle': [
                {'type': 'navigate', 'target': 'back'},
                {'type': 'set_variable', 'target': 'v', 'value': 'true'},
            ],
        }}})

        self.assertEqual(['model.items.menu.on_idle[0]'], violations)

    def test_violations_in_the_chains_that_follow_an_uninstall___are_flagged(self):
        violations = _chain_violations(self._model_with_chain([{
            'ui': 'uninstall_db',
            'on_success': [
                {'type': 'navigate', 'target': 'back'},
                {'type': 'set_variable', 'target': 'v', 'value': 'true'},
            ],
            'on_failure': [
                {'type': 'navigate', 'target': 'back'},
                {'type': 'set_variable', 'target': 'v', 'value': 'false'},
            ],
        }]))

        self.assertEqual([
            'model.items.menu.entries[0].actions.ok[0].on_success[0]',
            'model.items.menu.entries[0].actions.ok[0].on_failure[0]',
        ], violations)

    @staticmethod
    def _model_with_chain(chain):
        return {'items': {'menu': {'entries': [{'actions': {'ok': chain}}]}}}


class ToolsMenuActionApplication(UiApplication):
    def __init__(self, action_chain, initial_values, confirm_action_title=None):
        self.action_chain = action_chain
        self.initial_values = initial_values
        self.confirm_action_titles = self._confirm_action_titles(confirm_action_title)
        self.ui = None
        self.confirms = []
        self.last_confirm = None
        self.messages = []
        self.mister_ini_effects = []

    def initialize_ui(self, ui: UiContext) -> UiSectionFactory:
        self.ui = ui
        for key, value in self.initial_values.items():
            ui.set_value(key, value)
        ui.add_custom_effects({
            'mister_ini_add': lambda effect: self.mister_ini_effects.append(effect),
            'mister_ini_del': lambda effect: self.mister_ini_effects.append(effect),
        })
        return ToolsMenuSectionFactory(self)

    def next_confirm_action_title(self):
        if len(self.confirm_action_titles) == 0:
            return None

        return self.confirm_action_titles.pop(0)

    @staticmethod
    def _confirm_action_titles(confirm_action_title):
        if confirm_action_title is None:
            return []

        if isinstance(confirm_action_title, list):
            return list(confirm_action_title)

        return [confirm_action_title]


class RuntimeStub(UiRuntime):
    def initialize_runtime(self, cb):
        cb()

    def update(self) -> None:
        pass

    def interrupt(self) -> None:
        pass

    def resume(self) -> None:
        pass


class ToolsMenuSectionFactory(UiSectionFactory):
    def __init__(self, app):
        self.app = app

    def create_ui_section(self, ui_type: str, data: dict, _interpolator: Interpolator) -> UiSection:
        if ui_type == 'menu':
            return MenuActionSection(self.app.action_chain)

        if ui_type == 'confirm':
            self.app.confirms.append(data)
            self.app.last_confirm = data
            return ConfirmActionSection(data, self.app.next_confirm_action_title())

        if ui_type == 'message':
            self.app.messages.append(data)
            return MessageActionSection(data)

        raise ValueError(f'Unexpected ui_type: {ui_type}')


class MenuActionSection(UiSection):
    def __init__(self, action_chain):
        self.action_chain = action_chain
        self.processed = False

    def process_key(self):
        if self.processed:
            return EffectChain([{'type': 'navigate', 'target': 'exit_and_run'}])

        self.processed = True
        return EffectChain(self.action_chain)

    def reset(self) -> None:
        pass

    def clear(self) -> None:
        pass


class ConfirmActionSection(UiSection):
    def __init__(self, data, action_title):
        self.data = data
        self.action_title = action_title

    def process_key(self):
        if self.action_title is None:
            return EffectChain([{'type': 'navigate', 'target': 'exit_and_run'}])

        action = next(action for action in self.data['actions'] if action['title'] == self.action_title)
        return EffectChain(action['fixed'])

    def reset(self) -> None:
        pass

    def clear(self) -> None:
        pass


class MessageActionSection(UiSection):
    def __init__(self, data):
        self.data = data
        self.idle_done = False

    def process_key(self):
        if not self.idle_done and 'on_idle' in self.data:
            self.idle_done = True
            return EffectChain(self.data['on_idle'])

        return EffectChain(self.data.get('effects', [{'type': 'navigate', 'target': 'back'}]))

    def reset(self) -> None:
        pass

    def clear(self) -> None:
        pass


def zaparoo_frontend_add_effect():
    # Declared exactly as in the settings screen model.
    return {'type': 'mister_ini_add', 'variable': 'zaparoo_frontend_active',
            'target': {'mister': {'main': 'zaparoo/MiSTer_Zaparoo'}}}


def zaparoo_frontend_del_effect():
    # Declared exactly as in the settings screen model.
    return {'type': 'mister_ini_del', 'variable': 'zaparoo_frontend_active',
            'target': {'mister': {'main': 'zaparoo/MiSTer_Zaparoo'},
                       'menu': {'main': 'zaparoo/MiSTer_Zaparoo'}}}


def degauss_frontend_add_effect():
    # Declared exactly as in the settings screen model.
    return {'type': 'mister_ini_add', 'variable': 'degauss_frontend_active',
            'target': {'mister': {'main': 'degauss/MiSTer_Degauss'}}}


def degauss_frontend_del_effect():
    # Declared exactly as in the settings screen model.
    return {'type': 'mister_ini_del', 'variable': 'degauss_frontend_active',
            'target': {'mister': {'main': 'degauss/MiSTer_Degauss'},
                       'menu': {'main': 'degauss/MiSTer_Degauss'}}}
