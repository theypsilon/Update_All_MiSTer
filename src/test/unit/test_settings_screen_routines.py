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
import json
import os
import subprocess
import tempfile
import unittest
import zipfile
from copy import deepcopy
from unittest.mock import MagicMock, patch
from typing import Tuple

from test.advisories_service_tester import AdvisoriesServiceTester
from test.news_service_tester import NewsServiceTester
from test.fake_filesystem import FileSystemFactory
from test.spy_os_utils import SpyOsUtils
from test.testing_objects import downloader_ini, ini_with_db_ids
from test.ui_model_test_utils import gather_conditions, gather_used_effects
from test.update_all_service_tester import SettingsScreenTester, SettingsScreenPrinterStub, UiContextStub, default_databases, \
    local_store
from update_all.config import Config
from update_all.constants import FILE_MiSTer_ini, FILE_downloader_fingerprints_json, \
    FILE_downloader_launcher_update_script, FILE_downloader_launcher_downloader_script
from update_all.databases import AllDBs, MIRROR_ANDI_BR, all_dbs
from update_all.local_store import LocalStore
from update_all.other import GenericProvider
from update_all.retroaccount import BenefitState, ChipIdAttachResult
from update_all import settings_screen as settings_screen_module
from update_all.settings_screen import CHIP_ID_DEBUG_LOG_PATH, SettingsScreen
from update_all.settings_screen_model import settings_screen_model
from update_all.ui_engine import _Interpolator
from update_all.ui_engine_dialog_application import UiDialogDrawer, UiDialogDrawerFactory
from update_all.ui_model_utilities import Key, expand_type, gather_variable_declarations


class TestSettingsScreenRoutines(unittest.TestCase):

    def test_initialize_ui___fills_variables_that_are_declared_in_the_model(self):
        _, ui = tester()

        declared_variables = set(gather_variable_declarations(settings_screen_model()))
        initialized_variables = set(ui.variables.keys())

        intersection = declared_variables & initialized_variables

        self.assertGreaterEqual(len(intersection), 5)
        self.assertSetEqual(intersection, initialized_variables)

    def test_initialize_ui___fills_effects_that_are_used_in_the_model(self):
        _, ui = tester()

        used_effects = set(gather_used_effects(settings_screen_model()))
        initialized_effects = set(ui.effects.keys())

        self.assertGreaterEqual(len(initialized_effects), 5)
        self.assertEqual(used_effects, initialized_effects)

    def test_initialize_ui___adds_the_kinds_of_condition_that_are_used_in_the_model(self):
        _, ui = tester()

        used_kinds = {condition['type'] for condition in gather_conditions(settings_screen_model())}

        self.assertGreaterEqual(len(used_kinds), 1)
        self.assertEqual(used_kinds, set(ui.conditions))

    def test_initialize_ui___with_a_database_that_is_configured_and_not_installed___holds_only_for_the_kind_that_counts_the_configured_ones(self):
        file_system = _mister_with_installed_databases([])
        file_system.write_file_contents(downloader_ini, ini_with_db_ids(_SOME_DB))
        _, ui = tester(file_system=file_system)
        interpolator = _Interpolator({}, ui, ui.conditions)

        self.assertEqual((False, True), (
            interpolator.check({'type': 'any_database_installed', 'db_ids': [_SOME_DB]}),
            interpolator.check({'type': 'any_database_configured_or_installed', 'db_ids': [_SOME_DB]}),
        ))

    def test_initialize_ui___after_uninstalling_the_last_manual_that_was_installed___its_menu_offers_no_uninstall_any_more(self):
        model = settings_screen_model()
        drawer = _RecordingDrawer(keys={'Database Uninstalled': Key.ENTER})
        sut, ui, file_system = _settings_screen_on_a_mister(drawer, installed_db_ids=['ajgowans/manualsdb-3do'])
        section_factory = sut.initialize_ui(ui)
        interpolator = _Interpolator({}, ui, ui.conditions)
        manuals_menu = section_factory.create_ui_section('menu', _expanded_item(model, 'game_manuals_en_db_menu'), interpolator)
        manuals_menu.process_key()
        actions_before = drawer.actions()

        uninstall = _uninstall_screen_of(_entry_of(model, 'game_manuals_en_db_menu', '# 3DO')['actions']['uninstall'])
        section_factory.create_ui_section('uninstall_db', uninstall, interpolator).process_key()
        manuals_menu.process_key()

        self.assertEqual('{}', file_system.read_file_contents(FILE_downloader_fingerprints_json))
        self.assertIn('Uninstall All', actions_before)
        self.assertNotIn('Uninstall', drawer.actions())
        self.assertNotIn('Uninstall All', drawer.actions())

    def test_initialize_ui___makes_the_section_of_the_advisories_with_the_service_it_was_given(self):
        settings_screen_store, service_store = _store_with_acknowledged_advisories([]), _store_with_acknowledged_advisories(['first'])
        sut, ui = tester(store=settings_screen_store, advisories_service=_advisories_service_over(service_store), file_system=_mister_with_installed_databases([_SOME_DB]), initialize_ui=False)
        section = _advisories_section_of(sut, ui, *_THREE_ADVISORIES)

        in_turn = _advisory_in_turn(section)
        ui.set_value(_ADVISORY_TURN, 'done')
        next_in_turn = _advisory_in_turn(section)

        self.assertEqual(('second', 'third'), (in_turn, next_in_turn))
        self.assertEqual(['first', 'second'], service_store.get_acknowledged_advisories())
        self.assertEqual([], settings_screen_store.get_acknowledged_advisories())

    def test_initialize_ui___every_time_the_settings_screen_is_opened___makes_a_new_section_of_the_advisories_with_the_service_it_was_given(self):
        settings_screen_store, service_store = _store_with_acknowledged_advisories([]), _store_with_acknowledged_advisories(['first'])
        sut, ui = tester(store=settings_screen_store, advisories_service=_advisories_service_over(service_store), file_system=_mister_with_installed_databases([_SOME_DB]), initialize_ui=False)
        section = _advisories_section_of(sut, ui, *_THREE_ADVISORIES)
        _advisory_in_turn(section)
        ui.set_value(_ADVISORY_TURN, 'later')
        same_opening = _advisory_in_turn(section)

        once_more = _advisory_in_turn(_advisories_section_of(sut, ui, *_THREE_ADVISORIES))

        self.assertEqual(('third', 'second'), (same_opening, once_more))
        self.assertEqual(['first'], service_store.get_acknowledged_advisories())
        self.assertEqual([], settings_screen_store.get_acknowledged_advisories())

    def test_initialize_ui___makes_the_section_of_the_news_with_the_service_it_was_given(self):
        settings_screen_store, service_store = _store_with_last_seen_news(0), _store_with_last_seen_news(_THREE_NEWS[0])
        sut, ui = tester(store=settings_screen_store, news_service=_news_service_over(service_store), initialize_ui=False)
        section = _news_section_of(sut, ui, *_THREE_NEWS)

        shown = _news_shown(section)
        shown_next = _news_shown(section)

        self.assertEqual((_THREE_NEWS[1], _THREE_NEWS[2]), (shown, shown_next))
        self.assertEqual((_THREE_NEWS[1], 0), (service_store.get_last_seen_news(), settings_screen_store.get_last_seen_news()))

    def test_initialize_ui___every_time_the_settings_screen_is_opened___makes_a_new_section_of_the_news_with_the_service_it_was_given(self):
        settings_screen_store, service_store = _store_with_last_seen_news(0), _store_with_last_seen_news(_THREE_NEWS[0])
        sut, ui = tester(store=settings_screen_store, news_service=_news_service_over(service_store), initialize_ui=False)
        _news_shown(_news_section_of(sut, ui, *_THREE_NEWS))

        once_more = _news_shown(_news_section_of(sut, ui, *_THREE_NEWS))

        self.assertEqual(_THREE_NEWS[1], once_more)
        self.assertEqual((_THREE_NEWS[0], 0), (service_store.get_last_seen_news(), settings_screen_store.get_last_seen_news()))

    def test_initialize_ui___makes_the_sections_of_the_advisories_and_of_the_news_each_with_its_own_service(self):
        store = _store_with_last_seen_news(0)
        sut, ui = tester(store=store, file_system=_mister_with_installed_databases([_SOME_DB]), initialize_ui=False)

        in_turn = _advisory_in_turn(_advisories_section_of(sut, ui, *_THREE_ADVISORIES))
        shown = _news_shown(_news_section_of(sut, ui, *_THREE_NEWS))

        self.assertEqual(('first', _THREE_NEWS[0]), (in_turn, shown))

    def test_reconcile_uninstalled_databases___with_a_database_that_is_out_of_the_catalog___switches_off_the_rest(self):
        config = Config(databases={'JTCORES'})
        sut, ui = tester(config=config)
        ui.set_value('jotego_updater', 'true')

        sut.reconcile_uninstalled_databases(ui, ('Some/Removed-DB', 'jtcores'))

        self.assertEqual('false', ui.get_value('jotego_updater'))
        self.assertFalse(config.is_database_enabled('JTCORES'))

    def test_reconcile_uninstalled_databases___with_a_manual___switches_it_off_and_unapplies_the_selection_of_all_of_them(self):
        uninstalled, kept = 'ajgowans/manualsdb-3do', 'ajgowans/manualsdb-megadrive'
        config = Config(databases={uninstalled, kept})
        sut, ui = tester(config=config)
        for db_id in (uninstalled, kept):
            ui.set_value(db_id, 'true')
        ui.set_value('ajgowans_manuals_dbs_general_selector', 'true')

        sut.reconcile_uninstalled_databases(ui, (uninstalled,))

        self.assertEqual(('false', 'true'), (ui.get_value(uninstalled), ui.get_value(kept)))
        self.assertEqual('false', ui.get_value('ajgowans_manuals_dbs_general_selector'))
        self.assertEqual((False, True), (config.is_database_enabled(uninstalled), config.is_database_enabled(kept)))

    def test_reconcile_uninstalled_databases___with_an_artwork_database___switches_it_off_and_unapplies_the_selection_of_all_of_them(self):
        uninstalled, kept = 'chipster6502/artworkdb-3do', 'chipster6502/artworkdb-nes'
        config = Config(databases={uninstalled, kept})
        sut, ui = tester(config=config)
        ui.set_value('chipster6502_artwork_dbs_general_selector', 'true')

        sut.reconcile_uninstalled_databases(ui, (uninstalled,))

        self.assertEqual(('false', 'true'), (ui.get_value(uninstalled), ui.get_value(kept)))
        self.assertEqual('false', ui.get_value('chipster6502_artwork_dbs_general_selector'))
        self.assertEqual((False, True), (config.is_database_enabled(uninstalled), config.is_database_enabled(kept)))

    def test_reconcile_uninstalled_databases___with_a_database_of_an_artwork_pack___unapplies_the_selection_of_that_pack_only(self):
        uninstalled, kept = 'chipster6502/artworkdb-3do-screenshots', 'chipster6502/artworkdb-nes-screenshots'
        config = Config(databases={uninstalled, kept})
        sut, ui = tester(config=config)
        for variable in ('chipster6502_artwork_dbs_general_selector',
                         'chipster6502_artwork_screenshots_dbs_general_selector',
                         'chipster6502_artwork_titles_dbs_general_selector'):
            ui.set_value(variable, 'true')

        sut.reconcile_uninstalled_databases(ui, (uninstalled,))

        self.assertEqual(('false', 'true'), (ui.get_value(uninstalled), ui.get_value(kept)))
        self.assertEqual('1', ui.get_value('chipster6502_artwork_screenshots_selected_count'))
        self.assertEqual('false', ui.get_value('chipster6502_artwork_screenshots_dbs_general_selector'))
        self.assertEqual('true', ui.get_value('chipster6502_artwork_titles_dbs_general_selector'))
        self.assertEqual('true', ui.get_value('chipster6502_artwork_dbs_general_selector'))

    def test_initialize_ui___with_missing_zaparoo_frontend_store_field___defaults_it_to_false(self):
        store = local_store()
        store.unwrap_props().pop('zaparoo_frontend_active', None)

        _, ui = tester(store=store)

        self.assertEqual('false', ui.get_value('zaparoo_frontend_active'))

    def test_initialize_ui___with_zaparoo_frontend_main_in_mister_ini___sets_frontend_active_true(self):
        file_system = FileSystemFactory.from_state(files={
            FILE_MiSTer_ini: {'content': '[mister]\nmain=zaparoo/MiSTer_Zaparoo\n'},
        }).create_for_system_scope()

        _, ui = tester(file_system=file_system)

        self.assertEqual('true', ui.get_value('zaparoo_frontend_active'))

    def test_initialize_ui___with_degauss_frontend_main_in_mister_ini___sets_degauss_frontend_active_true(self):
        file_system = FileSystemFactory.from_state(files={
            FILE_MiSTer_ini: {'content': '[mister]\nmain=degauss/MiSTer_Degauss\n'},
        }).create_for_system_scope()

        _, ui = tester(file_system=file_system)

        self.assertEqual('true', ui.get_value('degauss_frontend_active'))
        self.assertEqual('false', ui.get_value('zaparoo_frontend_active'))

    def test_initialize_ui___without_any_frontend_main_in_mister_ini___sets_frontends_inactive(self):
        file_system = FileSystemFactory.from_state(files={
            FILE_MiSTer_ini: {'content': '[mister]\nfoo=bar\n'},
        }).create_for_system_scope()

        _, ui = tester(file_system=file_system)

        self.assertEqual('false', ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('false', ui.get_value('degauss_frontend_active'))

    def test_initialize_ui___with_legacy_pending_zaparoo_store_true___ignores_store_field(self):
        store = local_store()
        store.unwrap_props()['zaparoo_frontend_active'] = True
        store.mark_as_cleaned()

        _, ui = tester(store=store)

        self.assertEqual('false', ui.get_value('zaparoo_frontend_active'))

    def test_calculate_names_char_code_warning___with_names_char18___returns_names_char_code_warning_equals_true(self):
        sut, ui = tester()
        ui.set_value('names_char_code', 'char18')
        sut.calculate_names_char_code_warning(ui)
        self.assertEqual(ui.get_value('names_char_code_warning'), 'false')

    def test_calculate_names_char_code_warning___with_names_char28___returns_names_char_code_warning_equals_false(self):
        sut, ui = tester()
        ui.set_value('names_char_code', 'char28')
        sut.calculate_names_char_code_warning(ui)
        self.assertEqual(ui.get_value('names_char_code_warning'), 'true')

    def test_calculate_names_char_code_warning___with_latin_1_mister_ini___does_not_crash(self):
        contents = b'rbf_hide_datecode=1\n[mister]\n; osd_rotate +90\xb0\n'
        file_system = FileSystemFactory.from_state(files={
            FILE_MiSTer_ini: {'content': ''},
        }).create_for_system_scope()
        original_read_file_contents = file_system.read_file_contents

        def read_file_contents(path):
            normalized_path = path.lower()
            if normalized_path == FILE_MiSTer_ini.lower() or normalized_path.endswith('/' + FILE_MiSTer_ini.lower()):
                raise UnicodeDecodeError('utf-8', contents, 26, 27, 'invalid start byte')
            return original_read_file_contents(path)

        file_system.read_file_contents = read_file_contents
        file_system.read_file_binary = lambda _path: contents
        sut, ui = tester(file_system=file_system)
        ui.set_value('names_char_code', 'char28')

        sut.calculate_names_char_code_warning(ui)

        self.assertEqual('false', ui.get_value('names_char_code_warning'))

    def test_initialize_ui___publishes_the_coin_op_benefit_releases_for_the_model_defaulting_to_public(self):
        _sut, ui = tester(retroaccount=_RetroAccountStub(coin_op_benefit_releases='beta'))
        self.assertEqual('beta', ui.get_value('retroaccount_coin_op_benefit_releases'))

        _sut, ui = tester(retroaccount=_RetroAccountStub(coin_op_benefit_releases=None))
        self.assertEqual('public', ui.get_value('retroaccount_coin_op_benefit_releases'))

    def test_initialize_ui___publishes_whether_the_jtbeta_benefit_is_active_for_the_model(self):
        _sut, ui = tester(retroaccount=_RetroAccountStub(jtbeta_access_state=BenefitState.ACTIVE))
        self.assertEqual('true', ui.get_value('retroaccount_jtbeta_benefit_active'))

        _sut, ui = tester(retroaccount=_RetroAccountStub(jtbeta_access_state=BenefitState.INACTIVE))
        self.assertEqual('false', ui.get_value('retroaccount_jtbeta_benefit_active'))

    def test_retroaccount_check_state___refreshes_the_jtbeta_benefit_when_the_sync_changes_it(self):
        retroaccount = _RetroAccountStub()
        sut, ui = tester(retroaccount=retroaccount)
        retroaccount.set_jtbeta_access_state(BenefitState.ACTIVE)

        sut.retroaccount_check_state(ui)

        self.assertEqual('true', ui.get_value('retroaccount_jtbeta_benefit_active'))

    def test_retroaccount_check_state___when_the_coin_op_integration_benefit_is_active___shows_it_as_active(self):
        retroaccount = _RetroAccountStub()
        sut, ui = tester(retroaccount=retroaccount)
        retroaccount.set_coin_op_access_state(BenefitState.ACTIVE)

        sut.retroaccount_check_state(ui)

        self.assertEqual('Active', ui.get_value('retroaccount_coin_op_access'))
        self.assertEqual('This benefit is active!', ui.get_value('retroaccount_coin_op_access_support'))

    def test_retroaccount_check_state___when_the_coin_op_integration_benefit_is_inactive___tells_how_to_unlock_it(self):
        retroaccount = _RetroAccountStub()
        sut, ui = tester(retroaccount=retroaccount)
        retroaccount.set_coin_op_access_state(BenefitState.INACTIVE)

        sut.retroaccount_check_state(ui)

        self.assertEqual('Inactive', ui.get_value('retroaccount_coin_op_access'))
        self.assertEqual('Support theypsilon and Coin-Op Collection on Patreon to unlock this benefit.', ui.get_value('retroaccount_coin_op_access_support'))

    def test_download_beta_cores_text___describes_auto_with_the_resolved_choice_and_manual_choices_plainly(self):
        _sut, ui = tester(config=Config(databases=default_databases(), download_beta_cores=True))
        text = ui.formatters['download_beta_cores_text']

        self.assertEqual('Auto (Yes)', text('true'))
        ui.set_value('jtcores_private_releases_auto', 'false')
        self.assertEqual('Yes', text('false'))
        ui.set_value('download_beta_cores', 'false')
        self.assertEqual('No', text('false'))

    def test_retroaccount_check_state___refreshes_the_coin_op_benefit_releases_when_the_sync_changes_them(self):
        retroaccount = _RetroAccountStub(coin_op_benefit_releases=None)
        sut, ui = tester(retroaccount=retroaccount)
        retroaccount.set_coin_op_benefit_releases('alpha')

        sut.retroaccount_check_state(ui)

        self.assertEqual('alpha', ui.get_value('retroaccount_coin_op_benefit_releases'))

    def test_coin_op_collection_releases_text___describes_auto_with_the_resolved_releases_and_manual_choices_plainly(self):
        sut, ui = tester(config=Config(databases=default_databases(), coin_op_collection_releases='beta'))
        text = ui.formatters['coin_op_collection_releases_text']

        self.assertEqual('Auto (Public and Beta)', text('true'))
        ui.set_value('coin_op_collection_releases_auto', 'false')
        self.assertEqual('Public and Beta', text('false'))
        ui.set_value('coin_op_collection_releases', 'alpha')
        self.assertEqual('Public, Beta and Alpha', text('false'))

    def test_retroachievements_db_toggle___when_disabled___enables_db_and_sets_service_status(self):
        config = Config(databases=default_databases())
        service = _RetroAchievementsServiceStub(enable_status='missing_credentials')
        sut, ui = tester(config=config, retroachievements_service=service)

        sut.retroachievements_db_toggle(ui)

        self.assertEqual('true', ui.get_value(all_dbs('').RETROACHIEVEMENTS_DB.db_id))
        self.assertEqual('missing_credentials', ui.get_value('retroachievements_cfg_status'))
        self.assertEqual(1, service.prepare_enable_calls)
        self.assertEqual(0, service.disable_calls)

    def test_retroachievements_db_toggle___when_enabled___disables_db(self):
        retroachievements_db_id = all_dbs('').RETROACHIEVEMENTS_DB.db_id
        config = Config(databases=default_databases(add=[retroachievements_db_id]))
        service = _RetroAchievementsServiceStub(enable_status='ok')
        sut, ui = tester(config=config, retroachievements_service=service)

        sut.retroachievements_db_toggle(ui)

        self.assertEqual('false', ui.get_value(retroachievements_db_id))
        self.assertEqual('ok', ui.get_value('retroachievements_cfg_status'))
        self.assertEqual(0, service.prepare_enable_calls)
        self.assertEqual(0, service.disable_calls)

    def test_prepare_exit_without_save___restores_pending_unsaved_video_mode(self):
        service = _MisterVideoModeServiceStub()
        sut, _ui = tester(mister_video_mode_service=service)

        sut.prepare_exit_without_save()

        self.assertEqual(1, service.restore_calls)

    def test_calculate_needs_save___includes_mister_video_mode_label_for_unsaved_kept_mode(self):
        sut, ui = tester(mister_video_mode_service=_MisterVideoModeServiceStub(has_unsaved_kept_mode=True, ini_filename='MiSTer_alt.ini'))

        sut.calculate_needs_save(ui)

        self.assertEqual('true', ui.get_value('needs_save'))
        self.assertIn('MiSTer video mode (MiSTer_alt.ini)', ui.get_value('needs_save_file_list'))

    def test_initialize_ui___enables_direct_video_warning_only_when_vga_scaler_is_not_enabled(self):
        _sut, ui = tester(mister_video_mode_service=_MisterVideoModeServiceStub(direct_video=True, vga_scaler=False))

        self.assertEqual('true', ui.get_value('mister_video_direct_video_warning'))

    def test_initialize_ui___disables_direct_video_warning_when_vga_scaler_is_enabled(self):
        _sut, ui = tester(mister_video_mode_service=_MisterVideoModeServiceStub(direct_video=True, vga_scaler=True))

        self.assertEqual('false', ui.get_value('mister_video_direct_video_warning'))

    def test_initialize_ui___keeps_ajgowans_manuals_general_selector_from_store_even_when_all_manuals_dbs_are_enabled(self):
        manuals_db_ids = set(gather_variable_declarations(settings_screen_model(), "manuals"))
        config = Config(databases={*manuals_db_ids, all_dbs('').UPDATE_ALL_MISTER.db_id})
        store = local_store()
        store.set_ajgowans_manuals_dbs_general_selector(False)

        _sut, ui = tester(config=config, store=store)

        self.assertEqual('false', ui.get_value('ajgowans_manuals_dbs_general_selector'))

    def test_initialize_ui___keeps_chipster6502_artwork_general_selector_from_store_even_when_all_artwork_dbs_are_enabled(self):
        artwork_db_ids = set(gather_variable_declarations(settings_screen_model(), "artwork"))
        config = Config(databases={*artwork_db_ids, all_dbs('').UPDATE_ALL_MISTER.db_id})
        store = local_store()
        store.set_chipster6502_artwork_dbs_general_selector(False)

        _sut, ui = tester(config=config, store=store)

        self.assertEqual('false', ui.get_value('chipster6502_artwork_dbs_general_selector'))

    def test_initialize_ui___with_mirror_in_store___loads_it_into_the_mirror_variable(self):
        store = local_store()
        store.set_mirror(MIRROR_ANDI_BR)

        _sut, ui = tester(store=store)

        self.assertEqual(MIRROR_ANDI_BR, ui.get_value('mirror'))

    def test_initialize_ui___with_the_advisories_turned_on_or_off_in_the_store___loads_that_into_their_variable(self):
        for enabled, expected in ((True, 'true'), (False, 'false')):
            with self.subTest(enabled=enabled):
                store = local_store()
                store.set_advisories_enabled(enabled)

                _sut, ui = tester(store=store)

                self.assertEqual(expected, ui.get_value('advisories_enabled'))

    def test_initialize_ui___with_the_news_turned_on_or_off_in_the_store___loads_that_into_their_variable_whatever_the_advisories_are(self):
        for enabled, expected in ((True, 'true'), (False, 'false')):
            for advisories_enabled in (True, False):
                with self.subTest(enabled=enabled, advisories_enabled=advisories_enabled):
                    store = local_store()
                    store.set_news_enabled(enabled)
                    store.set_advisories_enabled(advisories_enabled)

                    _sut, ui = tester(store=store)

                    self.assertEqual((expected, str(advisories_enabled).lower()), (ui.get_value('news_enabled'), ui.get_value('advisories_enabled')))

    def test_initialize_ui___without_mirror_anywhere___keeps_the_mirror_variable_on_a_value_the_formatter_reads_as_off(self):
        _sut, ui = tester()

        self.assertEqual('Off', settings_screen_model()['formatters']['mirror'][ui.get_value('mirror')])

    def test_initialize_ui___stores_media_fat_available_space_as_raw_bytes(self):
        file_system = FileSystemFactory.from_state(available_space={'/media/fat': 20 * 1024 * 1024 * 1024}).create_for_system_scope()
        sut, ui = tester(file_system=file_system)

        self.assertEqual(str(20 * 1024 * 1024 * 1024), ui.get_value('media_fat_available_space'))

    def test_calculate_arcade_organizer_folders___when_config_creation_fails___clears_folder_state(self):
        sut, ui = tester(ao_service=_ArcadeOrganizerServiceStub(config_exception=Exception('bad ao config')))
        ui.set_value('has_arcade_organizer_folders', 'true')
        ui.set_value('arcade_organizer_folders_list', 'old folder')

        sut.calculate_arcade_organizer_folders(ui)

        self.assertEqual('false', ui.get_value('has_arcade_organizer_folders'))
        self.assertEqual('', ui.get_value('arcade_organizer_folders_list'))

    def test_calculate_arcade_organizer_folders___when_folder_calculation_fails___clears_folder_state(self):
        sut, ui = tester(ao_service=_ArcadeOrganizerServiceStub(folders_exception=Exception('bad folder calculation')))
        ui.set_value('has_arcade_organizer_folders', 'true')
        ui.set_value('arcade_organizer_folders_list', 'old folder')

        sut.calculate_arcade_organizer_folders(ui)

        self.assertEqual('false', ui.get_value('has_arcade_organizer_folders'))
        self.assertEqual('', ui.get_value('arcade_organizer_folders_list'))

    def test_select_all_ajgowans_manuals_dbs___toggle_all_enables_every_manual_db_and_selector(self):
        sut, ui = tester()

        result = sut.select_all_ajgowans_manuals_dbs(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('true', ui.get_value('ajgowans_manuals_dbs_general_selector'))
        for variable in gather_variable_declarations(settings_screen_model(), "manuals"):
            self.assertEqual('true', ui.get_value(variable))

    def test_select_all_ajgowans_manuals_dbs___toggle_with_selector_true_and_all_active_disables_every_manual_db_and_selector(self):
        manuals_db_ids = set(gather_variable_declarations(settings_screen_model(), "manuals"))
        config = Config(databases={*manuals_db_ids, all_dbs('').UPDATE_ALL_MISTER.db_id})
        store = local_store()
        store.set_ajgowans_manuals_dbs_general_selector(True)
        sut, ui = tester(config=config, store=store)

        result = sut.select_all_ajgowans_manuals_dbs(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('ajgowans_manuals_dbs_general_selector'))
        for variable in gather_variable_declarations(settings_screen_model(), "manuals"):
            self.assertEqual('false', ui.get_value(variable))

    def test_select_all_ajgowans_manuals_dbs___toggle_with_selector_true_and_any_inactive_only_unapplies_selector(self):
        manuals_db_ids = set(gather_variable_declarations(settings_screen_model(), "manuals"))
        config = Config(databases={*manuals_db_ids, all_dbs('').UPDATE_ALL_MISTER.db_id})
        store = local_store()
        store.set_ajgowans_manuals_dbs_general_selector(True)
        sut, ui = tester(config=config, store=store)
        ui.set_value('ajgowans/manualsdb-3do', 'false')

        result = sut.select_all_ajgowans_manuals_dbs(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('ajgowans_manuals_dbs_general_selector'))
        self.assertEqual('false', ui.get_value('ajgowans/manualsdb-3do'))
        for variable in gather_variable_declarations(settings_screen_model(), "manuals"):
            if variable == 'ajgowans/manualsdb-3do':
                continue
            self.assertEqual('true', ui.get_value(variable))

    def test_select_all_ajgowans_manuals_dbs___unapply_only_unapplies_selector(self):
        store = local_store()
        store.set_ajgowans_manuals_dbs_general_selector(True)
        sut, ui = tester(store=store)
        ui.set_value('ajgowans/manualsdb-3do', 'true')

        result = sut.select_all_ajgowans_manuals_dbs(ui, {'action': 'unapply'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('ajgowans_manuals_dbs_general_selector'))
        self.assertEqual('true', ui.get_value('ajgowans/manualsdb-3do'))

    def test_select_all_chipster6502_artwork_dbs___toggle_all_enables_every_artwork_db_and_selector(self):
        sut, ui = tester()

        result = sut.select_all_chipster6502_artwork_dbs(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('true', ui.get_value('chipster6502_artwork_dbs_general_selector'))
        for variable in gather_variable_declarations(settings_screen_model(), "artwork"):
            self.assertEqual('true', ui.get_value(variable))

    def test_select_all_chipster6502_artwork_dbs___toggle_with_selector_true_and_all_active_disables_all(self):
        artwork_db_ids = set(gather_variable_declarations(settings_screen_model(), "artwork"))
        config = Config(databases={*artwork_db_ids, all_dbs('').UPDATE_ALL_MISTER.db_id})
        store = local_store()
        store.set_chipster6502_artwork_dbs_general_selector(True)
        sut, ui = tester(config=config, store=store)

        result = sut.select_all_chipster6502_artwork_dbs(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('chipster6502_artwork_dbs_general_selector'))
        for variable in gather_variable_declarations(settings_screen_model(), "artwork"):
            self.assertEqual('false', ui.get_value(variable))

    def test_select_all_chipster6502_artwork_dbs___toggle_with_any_inactive_only_unapplies_selector(self):
        artwork_db_ids = set(gather_variable_declarations(settings_screen_model(), "artwork"))
        config = Config(databases={*artwork_db_ids, all_dbs('').UPDATE_ALL_MISTER.db_id})
        store = local_store()
        store.set_chipster6502_artwork_dbs_general_selector(True)
        sut, ui = tester(config=config, store=store)
        ui.set_value('chipster6502/artworkdb-3do', 'false')

        result = sut.select_all_chipster6502_artwork_dbs(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('chipster6502_artwork_dbs_general_selector'))
        self.assertEqual('false', ui.get_value('chipster6502/artworkdb-3do'))
        for variable in gather_variable_declarations(settings_screen_model(), "artwork"):
            if variable != 'chipster6502/artworkdb-3do':
                self.assertEqual('true', ui.get_value(variable))

    def test_select_all_chipster6502_artwork_dbs___unapply_only_unapplies_selector(self):
        store = local_store()
        store.set_chipster6502_artwork_dbs_general_selector(True)
        sut, ui = tester(store=store)
        ui.set_value('chipster6502/artworkdb-3do', 'true')

        result = sut.select_all_chipster6502_artwork_dbs(ui, {'action': 'unapply'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('chipster6502_artwork_dbs_general_selector'))
        self.assertEqual('true', ui.get_value('chipster6502/artworkdb-3do'))

    def test_initialize_ui___restores_default_and_individual_artwork_style_identifiers(self):
        config = Config(
            databases=default_databases(),
            artwork_default_style='mixrbv2',
            artwork_db_styles={'chipster6502/artworkdb-nes': 'box3d'},
        )

        _, ui = tester(config=config)

        self.assertEqual('mixrbv2', ui.get_value('chipster6502_artwork_default_style'))
        self.assertEqual('box3d', ui.get_value('chipster6502/artworkdb-nes_style'))
        self.assertEqual('mixrbv2', ui.get_value('chipster6502/artworkdb-snes_style'))

    def test_apply_chipster6502_artwork_style_to_selected___changes_enabled_dbs_and_preserves_disabled_override(self):
        enabled = {'chipster6502/artworkdb-nes', 'chipster6502/artworkdb-snes'}
        config = Config(
            databases={*default_databases(), *enabled},
            artwork_db_styles={'chipster6502/artworkdb-3do': 'box3d'},
        )
        sut, ui = tester(config=config)
        ui.set_value('chipster6502/artworkdb-snes_style', 'box3d')

        result = sut.apply_chipster6502_artwork_style_to_selected(ui, {'style': 'mixrbv2'})

        self.assertEqual('clear_window', result)
        self.assertEqual('mixrbv2', ui.get_value('chipster6502/artworkdb-nes_style'))
        self.assertEqual('mixrbv2', ui.get_value('chipster6502/artworkdb-snes_style'))
        self.assertEqual('box3d', ui.get_value('chipster6502/artworkdb-3do_style'))
        self.assertEqual('mixrbv2', ui.get_value('chipster6502/artworkdb-atari5200_style'))
        self.assertEqual('mixrbv2', ui.get_value('chipster6502_artwork_default_style'))
        self.assertEqual('mixrbv2', ui.get_value('chipster6502_artwork_selected_style'))
        self.assertEqual('2', ui.get_value('chipster6502_artwork_selected_count'))

    def test_apply_chipster6502_artwork_style_to_selected___with_no_enabled_dbs_does_nothing(self):
        sut, ui = tester()

        result = sut.apply_chipster6502_artwork_style_to_selected(ui, {'style': 'box3d'})

        self.assertIsNone(result)
        self.assertEqual('box2d', ui.get_value('chipster6502_artwork_default_style'))
        self.assertEqual('box2d', ui.get_value('chipster6502/artworkdb-nes_style'))

    def test_apply_chipster6502_artwork_style_to_selected___preserves_disabled_explicit_default_style(self):
        sut, ui = tester()
        sut.set_chipster6502_artwork_db_style(ui, {
            'target': 'chipster6502/artworkdb-nes_style',
            'style': 'box2d',
        })
        ui.set_value('chipster6502/artworkdb-snes', 'true')

        sut.apply_chipster6502_artwork_style_to_selected(ui, {'style': 'box3d'})

        self.assertEqual('box2d', ui.get_value('chipster6502/artworkdb-nes_style'))
        self.assertEqual('box3d', ui.get_value('chipster6502/artworkdb-snes_style'))

    def test_set_chipster6502_artwork_db_style___creates_mixed_summary_without_unapplying_select_all(self):
        artwork_db_ids = set(gather_variable_declarations(settings_screen_model(), 'artwork'))
        config = Config(databases={*default_databases(), *artwork_db_ids})
        store = local_store()
        store.set_chipster6502_artwork_dbs_general_selector(True)
        sut, ui = tester(config=config, store=store)

        result = sut.set_chipster6502_artwork_db_style(ui, {
            'target': 'chipster6502/artworkdb-nes_style',
            'style': 'box3d',
        })

        self.assertEqual('clear_window', result)
        self.assertEqual('box3d', ui.get_value('chipster6502/artworkdb-nes_style'))
        self.assertEqual('mixed', ui.get_value('chipster6502_artwork_selected_style'))
        self.assertEqual('true', ui.get_value('chipster6502_artwork_dbs_general_selector'))

    def test_select_all_chipster6502_artwork_dbs___deselecting_preserves_individual_styles(self):
        sut, ui = tester()
        ui.set_value('chipster6502/artworkdb-nes_style', 'box3d')

        sut.select_all_chipster6502_artwork_dbs(ui, {'action': 'toggle'})
        sut.select_all_chipster6502_artwork_dbs(ui, {'action': 'toggle'})

        self.assertEqual('box3d', ui.get_value('chipster6502/artworkdb-nes_style'))
        self.assertEqual('none', ui.get_value('chipster6502_artwork_selected_style'))
        self.assertEqual('0', ui.get_value('chipster6502_artwork_selected_count'))

    def test_select_all_chipster6502_artwork_pack_dbs___toggle_enables_every_pack_db_and_selector_but_not_box_art(self):
        sut, ui = tester()

        result = sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'screenshots', 'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('true', ui.get_value('chipster6502_artwork_screenshots_dbs_general_selector'))
        self.assertEqual('39', ui.get_value('chipster6502_artwork_screenshots_selected_count'))
        for variable in gather_variable_declarations(settings_screen_model(), 'artwork_screenshots'):
            self.assertEqual('true', ui.get_value(variable))
        for variable in [*gather_variable_declarations(settings_screen_model(), 'artwork_titles'),
                         *gather_variable_declarations(settings_screen_model(), 'artwork')]:
            self.assertEqual('false', ui.get_value(variable))
        self.assertEqual('false', ui.get_value('chipster6502_artwork_titles_dbs_general_selector'))

    def test_select_all_chipster6502_artwork_pack_dbs___toggle_with_selector_true_and_all_active_disables_all(self):
        title_db_ids = set(gather_variable_declarations(settings_screen_model(), 'artwork_titles'))
        store = local_store()
        store.set_chipster6502_artwork_titles_dbs_general_selector(True)
        sut, ui = tester(config=Config(databases={*default_databases(), *title_db_ids}), store=store)
        self.assertEqual('39', ui.get_value('chipster6502_artwork_titles_selected_count'))

        result = sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'titles', 'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('chipster6502_artwork_titles_dbs_general_selector'))
        self.assertEqual('0', ui.get_value('chipster6502_artwork_titles_selected_count'))
        for variable in title_db_ids:
            self.assertEqual('false', ui.get_value(variable))

    def test_select_all_chipster6502_artwork_pack_dbs___toggle_with_any_inactive_only_unapplies_selector(self):
        store = local_store()
        store.set_chipster6502_artwork_screenshots_dbs_general_selector(True)
        sut, ui = tester(store=store)
        ui.set_value('chipster6502/artworkdb-nes-screenshots', 'true')

        result = sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'screenshots', 'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('chipster6502_artwork_screenshots_dbs_general_selector'))
        self.assertEqual('true', ui.get_value('chipster6502/artworkdb-nes-screenshots'))

    def test_select_all_chipster6502_artwork_pack_dbs___unapply_refreshes_the_selected_count(self):
        store = local_store()
        store.set_chipster6502_artwork_screenshots_dbs_general_selector(True)
        sut, ui = tester(store=store)
        ui.set_value('chipster6502/artworkdb-nes-screenshots', 'true')
        ui.set_value('chipster6502/artworkdb-snes-screenshots', 'true')

        result = sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'screenshots', 'action': 'unapply'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('chipster6502_artwork_screenshots_dbs_general_selector'))
        self.assertEqual('2', ui.get_value('chipster6502_artwork_screenshots_selected_count'))

    def test_select_all_chipster6502_artwork_pack_dbs___with_unknown_pack___raises(self):
        sut, ui = tester()

        with self.assertRaises(KeyError):
            sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'box2d', 'action': 'toggle'})

    def test_select_all_chipster6502_artwork_kinds___toggle_selects_every_box_art_screenshots_and_titles_db(self):
        sut, ui = tester()
        ui.set_value('chipster6502/artworkdb-nes-titles', 'true')

        result = sut.select_all_chipster6502_artwork_kinds(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('true', ui.get_value('chipster6502_artwork_kinds_general_selector'))
        for selector in ('chipster6502_artwork_dbs_general_selector',
                         'chipster6502_artwork_screenshots_dbs_general_selector',
                         'chipster6502_artwork_titles_dbs_general_selector'):
            self.assertEqual('true', ui.get_value(selector))
        for group in ('artwork', 'artwork_screenshots', 'artwork_titles'):
            for variable in gather_variable_declarations(settings_screen_model(), group):
                self.assertEqual('true', ui.get_value(variable))
        self.assertEqual('39', ui.get_value('chipster6502_artwork_selected_count'))
        self.assertEqual('39', ui.get_value('chipster6502_artwork_titles_selected_count'))

    def test_select_all_chipster6502_artwork_kinds___toggle_twice_deselects_every_kind(self):
        sut, ui = tester()

        sut.select_all_chipster6502_artwork_kinds(ui, {'action': 'toggle'})
        result = sut.select_all_chipster6502_artwork_kinds(ui, {'action': 'toggle'})

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('chipster6502_artwork_kinds_general_selector'))
        for group in ('artwork', 'artwork_screenshots', 'artwork_titles'):
            for variable in gather_variable_declarations(settings_screen_model(), group):
                self.assertEqual('false', ui.get_value(variable))

    def test_select_all_chipster6502_artwork_kinds___with_one_kind_already_selected___keeps_it_and_selects_the_rest(self):
        sut, ui = tester()
        sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'screenshots', 'action': 'toggle'})

        sut.select_all_chipster6502_artwork_kinds(ui, {'action': 'toggle'})

        self.assertEqual('true', ui.get_value('chipster6502_artwork_screenshots_dbs_general_selector'))
        self.assertEqual('39', ui.get_value('chipster6502_artwork_screenshots_selected_count'))
        self.assertEqual('true', ui.get_value('chipster6502_artwork_kinds_general_selector'))

    def test_select_all_chipster6502_artwork_kinds___turns_off_when_any_kind_unapplies_its_select_all(self):
        sut, ui = tester()
        sut.select_all_chipster6502_artwork_kinds(ui, {'action': 'toggle'})
        ui.set_value('chipster6502/artworkdb-nes-titles', 'false')

        sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'titles', 'action': 'unapply'})

        self.assertEqual('false', ui.get_value('chipster6502_artwork_kinds_general_selector'))
        self.assertEqual('true', ui.get_value('chipster6502_artwork_dbs_general_selector'))

    def test_initialize_ui___with_every_kind_select_all_in_store___turns_on_the_all_kinds_selector(self):
        store = local_store()
        store.set_chipster6502_artwork_dbs_general_selector(True)
        store.set_chipster6502_artwork_screenshots_dbs_general_selector(True)
        store.set_chipster6502_artwork_titles_dbs_general_selector(True)

        _, ui = tester(store=store)

        self.assertEqual('true', ui.get_value('chipster6502_artwork_kinds_general_selector'))

    def test_initialize_ui___with_only_some_kinds_select_all_in_store___keeps_the_all_kinds_selector_off(self):
        store = local_store()
        store.set_chipster6502_artwork_dbs_general_selector(True)
        store.set_chipster6502_artwork_titles_dbs_general_selector(True)

        _, ui = tester(store=store)

        self.assertEqual('false', ui.get_value('chipster6502_artwork_kinds_general_selector'))

    def test_initialize_ui___restores_artwork_pack_selectors_from_store_and_counts_enabled_pack_dbs(self):
        config = Config(databases={
            *default_databases(),
            'chipster6502/artworkdb-nes-screenshots',
            'chipster6502/artworkdb-nes-titles', 'chipster6502/artworkdb-snes-titles', 'chipster6502/artworkdb-psx-titles',
        })
        store = local_store()
        store.set_chipster6502_artwork_titles_dbs_general_selector(True)

        _, ui = tester(config=config, store=store)

        self.assertEqual('false', ui.get_value('chipster6502_artwork_screenshots_dbs_general_selector'))
        self.assertEqual('true', ui.get_value('chipster6502_artwork_titles_dbs_general_selector'))
        self.assertEqual('1', ui.get_value('chipster6502_artwork_screenshots_selected_count'))
        self.assertEqual('3', ui.get_value('chipster6502_artwork_titles_selected_count'))
        self.assertEqual('0', ui.get_value('chipster6502_artwork_selected_count'))

    def test_extract_chip_id___when_not_mister___stores_failure_and_does_not_start_extraction(self):
        sut, ui = tester(config=Config(databases=default_databases(), not_mister=True))
        sut._queue_detached_chip_id_extraction = MagicMock()
        sut._run_chip_id_extraction_without_update_all_relaunch = MagicMock()

        result = sut.extract_chip_id(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('FAILURE_NOT_MISTER', ui.get_value('retroaccount_extract_chip_id_result'))
        sut._queue_detached_chip_id_extraction.assert_not_called()
        sut._run_chip_id_extraction_without_update_all_relaunch.assert_not_called()

    def test_extract_chip_id___when_linker_pyz_is_missing___asks_for_full_update_and_does_not_start_extraction(self):
        config = Config(databases=default_databases())
        file_system = chip_id_linker_file_system(config, pyz=False)
        sut, ui = tester(config=config, file_system=file_system)
        sut._run_chip_id_extraction_without_update_all_relaunch = MagicMock()

        with patch('update_all.settings_screen.is_mister_scripts_menu_fb_launch') as is_menu_launch:
            result = sut.extract_chip_id(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('FAILURE_LINKER_PYZ_MISSING', ui.get_value('retroaccount_extract_chip_id_result'))
        self.assertEqual('Full update required', ui.get_value('retroaccount_device_verification_description'))
        self.assertEqual(
            'Run a full Update All before linking FPGA ID.',
            ui.get_value('retroaccount_device_verification_message')
        )
        self.assertEqual('', ui.get_value('retroaccount_verified_chip_id_message'))
        is_menu_launch.assert_not_called()
        sut._run_chip_id_extraction_without_update_all_relaunch.assert_not_called()

    def test_extract_chip_id___when_rbf_is_missing___asks_for_full_update_and_does_not_start_extraction(self):
        config = Config(databases=default_databases())
        file_system = chip_id_linker_file_system(config, rbf=False)
        sut, ui = tester(config=config, file_system=file_system)
        sut._run_chip_id_extraction_without_update_all_relaunch = MagicMock()

        with patch('update_all.settings_screen.is_mister_scripts_menu_fb_launch') as is_menu_launch:
            result = sut.extract_chip_id(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('FAILURE_RBF_MISSING', ui.get_value('retroaccount_extract_chip_id_result'))
        self.assertEqual('Full update required', ui.get_value('retroaccount_device_verification_description'))
        self.assertEqual(
            'Run a full Update All before linking FPGA ID.',
            ui.get_value('retroaccount_device_verification_message')
        )
        self.assertEqual('', ui.get_value('retroaccount_verified_chip_id_message'))
        is_menu_launch.assert_not_called()
        sut._run_chip_id_extraction_without_update_all_relaunch.assert_not_called()

    def test_extract_chip_id___when_not_scripts_menu_framebuffer_launch___runs_extraction_without_relaunch_and_attaches(self):
        retroaccount = _RetroAccountStub()
        config = Config(databases=default_databases())
        sut, ui = tester(config=config, file_system=chip_id_linker_file_system(config), retroaccount=retroaccount)
        sut._run_chip_id_extraction_without_update_all_relaunch = MagicMock(return_value='0123456789abcdef')

        with patch('update_all.settings_screen.is_mister_scripts_menu_fb_launch', return_value=False):
            result = sut.extract_chip_id(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('0123456789abcdef', ui.get_value('retroaccount_extract_chip_id_result'))
        self.assertEqual('0123456789abcdef', config.chip_id_result)
        self.assertEqual(['0123456789abcdef'], retroaccount.attach_calls)
        self.assertEqual(1, retroaccount.mister_sync_calls)
        self.assertEqual('true', ui.get_value('retroaccount_device_verified'))
        self.assertEqual('Linking successful!', ui.get_value('retroaccount_device_verification_message'))
        self.assertEqual('FPGA ID: 0123456789abcdef', ui.get_value('retroaccount_verified_chip_id_message'))

    def test_extract_chip_id___when_not_scripts_menu_framebuffer_launch_and_extraction_fails___does_not_attach(self):
        retroaccount = _RetroAccountStub()
        config = Config(databases=default_databases())
        sut, ui = tester(config=config, file_system=chip_id_linker_file_system(config), retroaccount=retroaccount)
        sut._run_chip_id_extraction_without_update_all_relaunch = MagicMock(return_value='FAILURE_LOAD_CORE_FIFO')

        with patch('update_all.settings_screen.is_mister_scripts_menu_fb_launch', return_value=False):
            result = sut.extract_chip_id(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('FAILURE_LOAD_CORE_FIFO', ui.get_value('retroaccount_extract_chip_id_result'))
        self.assertEqual([], retroaccount.attach_calls)
        self.assertEqual(0, retroaccount.mister_sync_calls)

    def test_extract_chip_id___when_mister___queues_detached_worker_and_exits_immediately(self):
        config = Config(databases=default_databases())
        sut, ui = tester(config=config, file_system=chip_id_linker_file_system(config))
        sut._queue_detached_chip_id_extraction = MagicMock(return_value='EXTRACTION_STARTED')

        with patch('update_all.settings_screen.is_mister_scripts_menu_fb_launch', return_value=True):
            with self.assertRaises(SystemExit) as e:
                sut.extract_chip_id(ui)

        self.assertEqual(0, e.exception.code)
        self.assertEqual('EXTRACTION_STARTED', ui.get_value('retroaccount_extract_chip_id_result'))
        sut._queue_detached_chip_id_extraction.assert_called_once_with()

    def test_extract_chip_id___when_worker_staging_fails___shows_failure_without_exiting(self):
        config = Config(databases=default_databases())
        sut, ui = tester(config=config, file_system=chip_id_linker_file_system(config))
        sut._queue_detached_chip_id_extraction = MagicMock(return_value='FAILURE_STAGING')

        with patch('update_all.settings_screen.is_mister_scripts_menu_fb_launch', return_value=True):
            result = sut.extract_chip_id(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('FAILURE_STAGING', ui.get_value('retroaccount_extract_chip_id_result'))
        self.assertEqual('FPGA ID linking failed', ui.get_value('retroaccount_device_verification_description'))
        self.assertEqual('Could not link FPGA ID. Try again later.', ui.get_value('retroaccount_device_verification_message'))
        sut._queue_detached_chip_id_extraction.assert_called_once_with()

    def test_initialize_ui___loads_chip_id_result_from_config_for_retroaccount_menu(self):
        _sut, ui = tester(config=Config(databases=default_databases(), chip_id_result='0123456789abcdef'))

        self.assertEqual('FPGA ID link pending', ui.get_value('retroaccount_device_verification_description'))

    def test_initialize_ui___loads_verified_device_state_for_retroaccount_menu(self):
        retroaccount = _RetroAccountStub(device_verified=True)

        _sut, ui = tester(retroaccount=retroaccount)

        self.assertEqual('true', ui.get_value('retroaccount_device_verified'))
        self.assertEqual('FPGA ID linked: 0123456789abcdef', ui.get_value('retroaccount_device_verification_description'))
        self.assertEqual('FPGA ID: 0123456789abcdef', ui.get_value('retroaccount_verified_chip_id_message'))

    def test_initialize_ui___loads_device_label_and_account_description_formatters(self):
        retroaccount = _RetroAccountStub(device_label='MiSTer Living Room Cabinet')

        _sut, ui = tester(retroaccount=retroaccount)

        self.assertEqual('MiSTer Living Room Cabinet', ui.get_value('device_label'))
        self.assertEqual(
            'Device label: MiSTer Living Room Cabinet',
            ui.formatters['device_label_message']('MiSTer Living Room Cabinet')
        )
        self.assertEqual('Device label: Not available', ui.formatters['device_label_message'](''))

    def test_retroaccount_check_state___refreshes_device_verification_state(self):
        retroaccount = _RetroAccountStub(device_verified=True)
        sut, ui = tester(config=Config(databases=default_databases(), chip_id_result='0123456789abcdef'), retroaccount=retroaccount)
        retroaccount._device_verified = False
        ui.set_value('retroaccount_update_all_extras', 'Checking...')
        ui.set_value('retroaccount_jtbeta_access', 'Checking...')
        ui.set_value('retroaccount_checking', '')

        result = sut.retroaccount_check_state(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('false', ui.get_value('retroaccount_device_verified'))
        self.assertEqual('FPGA ID link pending', ui.get_value('retroaccount_device_verification_description'))

    def test_retroaccount_check_state___refreshes_device_label(self):
        retroaccount = _RetroAccountStub()
        sut, ui = tester(retroaccount=retroaccount)
        retroaccount._device_label = 'MiSTer Living Room'
        ui.set_value('retroaccount_update_all_extras', 'Checking...')
        ui.set_value('retroaccount_jtbeta_access', 'Checking...')
        ui.set_value('retroaccount_checking', '')

        result = sut.retroaccount_check_state(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual('MiSTer Living Room', ui.get_value('device_label'))

    def test_start_detached_chip_id_extraction___starts_linker_command_with_resolved_paths(self):
        with tempfile.TemporaryDirectory() as base_path:
            config = Config(base_path=base_path, base_system_path=base_path, databases=default_databases())
            file_system = FileSystemFactory.from_state(config=config, files={
                'Scripts/.config/update_all/update_all.pyz': {'content': 'pyz'},
                'Scripts/.config/update_all/Linker.rbf': {'content': 'rbf'},
            }).create_for_system_scope()
            sut, _ui = tester(config=config, file_system=file_system)
            process = MagicMock()
            process.pid = 456
            pyz_path = f'{base_path}/scripts/.config/update_all/update_all.pyz'
            rbf_path = f'{base_path}/scripts/.config/update_all/linker.rbf'
            update_all_dir = f'{base_path}/scripts'
            staged_pyz_path = f'{base_path}/staged-worker.pyz'
            startup_marker_path = f'{base_path}/worker.started'
            bootstrap_log_path = f'{base_path}/worker-bootstrap.log'

            with patch('update_all.settings_screen.sys.executable', '/usr/bin/python3'), \
                    patch('update_all.settings_screen.subprocess.Popen', return_value=process) as popen, \
                    patch('update_all.settings_screen._chip_id_worker_startup_marker_path', return_value=startup_marker_path), \
                    patch('update_all.settings_screen.CHIP_ID_BOOTSTRAP_LOG_PATH', bootstrap_log_path), \
                    patch.object(sut, '_stage_chip_id_worker_archive', return_value=staged_pyz_path) as stage_archive, \
                    patch.object(sut, '_wait_for_chip_id_worker_startup', return_value=True):
                result = _start_detached_chip_id_extraction(sut)

            self.assertEqual('EXTRACTION_STARTED', result)
            stage_archive.assert_called_once_with(pyz_path)
            popen.assert_called_once()
            self.assertEqual(
                [
                    '/usr/bin/python3', staged_pyz_path,
                    '--chip-id-linker', '--rbf', rbf_path,
                    '--update-all-dir', update_all_dir,
                    '--startup-marker', startup_marker_path,
                    '--log', CHIP_ID_DEBUG_LOG_PATH,
                ],
                popen.call_args.args[0],
            )
            self.assertEqual(subprocess.DEVNULL, popen.call_args.kwargs['stdin'])
            self.assertEqual(bootstrap_log_path, popen.call_args.kwargs['stdout'].name)
            self.assertEqual(subprocess.STDOUT, popen.call_args.kwargs['stderr'])
            self.assertTrue(popen.call_args.kwargs['start_new_session'])
            self.assertTrue(popen.call_args.kwargs['close_fds'])

    def test_start_detached_chip_id_extraction___uses_current_update_all_archive_even_without_pyz_extension(self):
        with tempfile.TemporaryDirectory() as base_path:
            config = Config(base_path=base_path, base_system_path=base_path, databases=default_databases())
            file_system = FileSystemFactory.from_state(config=config, files={
                'Scripts/.config/update_all/update_all.pyz': {'content': 'stale cached pyz'},
                'Scripts/.config/update_all/Linker.rbf': {'content': 'rbf'},
            }).create_for_system_scope()
            sut, _ui = tester(config=config, file_system=file_system)
            process = MagicMock()
            process.pid = 456
            current_archive_path = _temp_zipapp_with_suffix('.sh')
            rbf_path = f'{base_path}/scripts/.config/update_all/linker.rbf'
            update_all_dir = f'{base_path}/scripts'
            staged_pyz_path = f'{base_path}/staged-worker.pyz'
            startup_marker_path = f'{base_path}/worker.started'
            bootstrap_log_path = f'{base_path}/worker-bootstrap.log'

            with patch('update_all.settings_screen.sys.argv', [current_archive_path]), \
                    patch('update_all.settings_screen.sys.executable', '/usr/bin/python3'), \
                    patch('update_all.settings_screen.subprocess.Popen', return_value=process) as popen, \
                    patch('update_all.settings_screen._chip_id_worker_startup_marker_path', return_value=startup_marker_path), \
                    patch('update_all.settings_screen.CHIP_ID_BOOTSTRAP_LOG_PATH', bootstrap_log_path), \
                    patch.object(sut, '_stage_chip_id_worker_archive', return_value=staged_pyz_path) as stage_archive, \
                    patch.object(sut, '_wait_for_chip_id_worker_startup', return_value=True):
                result = _start_detached_chip_id_extraction(sut)

            self.assertEqual('EXTRACTION_STARTED', result)
            stage_archive.assert_called_once_with(current_archive_path)
            popen.assert_called_once()
            self.assertEqual(
                [
                    '/usr/bin/python3', staged_pyz_path,
                    '--chip-id-linker', '--rbf', rbf_path,
                    '--update-all-dir', update_all_dir,
                    '--startup-marker', startup_marker_path,
                    '--log', CHIP_ID_DEBUG_LOG_PATH,
                ],
                popen.call_args.args[0],
            )
            self.assertEqual(bootstrap_log_path, popen.call_args.kwargs['stdout'].name)
            self.assertEqual(subprocess.STDOUT, popen.call_args.kwargs['stderr'])
            _remove(current_archive_path)

    def test_start_detached_chip_id_extraction___when_staging_fails___does_not_fall_back_to_cached_archive(self):
        with tempfile.TemporaryDirectory() as base_path:
            config = Config(base_path=base_path, base_system_path=base_path, databases=default_databases())
            file_system = FileSystemFactory.from_state(config=config, files={
                'Scripts/.config/update_all/update_all.pyz': {'content': 'stale cached pyz'},
                'Scripts/.config/update_all/Linker.rbf': {'content': 'rbf'},
            }).create_for_system_scope()
            sut, _ui = tester(config=config, file_system=file_system)
            current_archive_path = _temp_zipapp_with_suffix('.sh')
            sut._pending_chip_id_extraction = MagicMock()

            with patch('update_all.settings_screen.sys.argv', [current_archive_path]), \
                    patch.object(sut, '_stage_chip_id_worker_archive', side_effect=OSError('tmpfs unavailable')) as stage_archive, \
                    patch('update_all.settings_screen.subprocess.Popen') as popen:
                result = _start_detached_chip_id_extraction(sut)

            self.assertEqual('FAILURE_STAGING', result)
            stage_archive.assert_called_once_with(current_archive_path)
            popen.assert_not_called()
            self.assertIsNone(sut._pending_chip_id_extraction)
            _remove(current_archive_path)

    def test_start_detached_chip_id_extraction___survives_original_archive_deletion_before_spawn(self):
        worker_main = (
            'import os\n'
            'import sys\n'
            'marker = sys.argv[sys.argv.index("--startup-marker") + 1]\n'
            'print("worker reached bootstrap", file=sys.stderr, flush=True)\n'
            'temporary_marker = marker + ".tmp"\n'
            'with open(temporary_marker, "w") as marker_file:\n'
            '    marker_file.write(str(os.getpid()))\n'
            '    marker_file.flush()\n'
            '    os.fsync(marker_file.fileno())\n'
            'os.replace(temporary_marker, marker)\n'
        )
        with tempfile.TemporaryDirectory() as base_path:
            config = Config(base_path=base_path, base_system_path=base_path, databases=default_databases())
            file_system = FileSystemFactory.from_state(config=config, files={
                'Scripts/.config/update_all/update_all.pyz': {'content': 'stale cached pyz'},
                'Scripts/.config/update_all/Linker.rbf': {'content': 'rbf'},
            }).create_for_system_scope()
            sut, _ui = tester(config=config, file_system=file_system)
            current_archive_path = _temp_zipapp_with_suffix('.sh', worker_main)
            staged_pyz_path = f'{base_path}/staged-worker.pyz'
            startup_marker_path = f'{base_path}/worker.started'
            bootstrap_log_path = f'{base_path}/worker-bootstrap.log'
            worker_processes = []
            real_popen = subprocess.Popen

            def start_worker(*args, **kwargs):
                process = real_popen(*args, **kwargs)
                worker_processes.append(process)
                return process

            with patch('update_all.settings_screen.sys.argv', [current_archive_path]), \
                    patch('update_all.settings_screen.CHIP_ID_WORKER_ARCHIVE_PATH', staged_pyz_path), \
                    patch('update_all.settings_screen.CHIP_ID_BOOTSTRAP_LOG_PATH', bootstrap_log_path), \
                    patch('update_all.settings_screen._chip_id_worker_startup_marker_path', return_value=startup_marker_path), \
                    patch('update_all.settings_screen.subprocess.Popen', side_effect=start_worker):
                result = sut._queue_detached_chip_id_extraction()
                os.remove(current_archive_path)
                sut._start_pending_chip_id_extraction_after_ui_shutdown()

            self.assertEqual('EXTRACTION_STARTED', result)
            self.assertEqual(0, worker_processes[0].wait(timeout=5))
            self.assertTrue(os.path.isfile(staged_pyz_path))
            self.assertFalse(os.path.exists(startup_marker_path))
            with open(bootstrap_log_path) as bootstrap_log:
                self.assertIn('worker reached bootstrap', bootstrap_log.read())

    def test_start_pending_chip_id_extraction___captures_stderr_when_worker_exits_before_handshake(self):
        with tempfile.TemporaryDirectory() as base_path:
            sut, _ui = tester()
            startup_marker_path = f'{base_path}/worker.started'
            bootstrap_log_path = f'{base_path}/worker-bootstrap.log'
            sut._pending_chip_id_extraction = settings_screen_module._PendingChipIdExtraction(
                command=[
                    settings_screen_module.sys.executable,
                    '-c',
                    'import sys; print("bootstrap failure", file=sys.stderr, flush=True); raise SystemExit(23)',
                ],
                startup_marker_path=startup_marker_path,
                bootstrap_log_path=bootstrap_log_path,
            )

            sut._start_pending_chip_id_extraction_after_ui_shutdown()

            self.assertFalse(os.path.exists(startup_marker_path))
            with open(bootstrap_log_path) as bootstrap_log:
                log = bootstrap_log.read()
            self.assertIn('bootstrap failure', log)
            self.assertIn('detached worker did not confirm startup', log)

    def test_wait_for_chip_id_worker_startup___stops_worker_after_timeout(self):
        sut, _ui = tester()
        process = MagicMock()
        process.poll.return_value = None

        with patch('update_all.settings_screen.os.path.isfile', return_value=False), \
                patch('update_all.settings_screen.time.monotonic', side_effect=[10.0, 25.0]), \
                patch.object(sut, '_stop_chip_id_worker') as stop_worker:
            result = sut._wait_for_chip_id_worker_startup(process, '/tmp/missing-worker-marker')

        self.assertFalse(result)
        stop_worker.assert_called_once_with(process)

    def test_start_detached_chip_id_extraction___when_linker_pyz_is_missing___stores_failure(self):
        with tempfile.TemporaryDirectory() as base_path:
            config = Config(base_path=base_path, base_system_path=base_path, databases=default_databases())
            file_system = FileSystemFactory.from_state(config=config, files={
                'Scripts/.config/update_all/Linker.rbf': {'content': 'rbf'},
            }).create_for_system_scope()
            sut, _ui = tester(config=config, file_system=file_system)

            with patch('update_all.settings_screen.subprocess.Popen') as popen:
                result = _start_detached_chip_id_extraction(sut)

            self.assertEqual('FAILURE_LINKER_PYZ_MISSING', result)
            popen.assert_not_called()

    def test_start_detached_chip_id_extraction___when_rbf_is_missing___stores_failure(self):
        with tempfile.TemporaryDirectory() as base_path:
            config = Config(base_path=base_path, base_system_path=base_path, databases=default_databases())
            file_system = FileSystemFactory.from_state(config=config, files={
                'Scripts/.config/update_all/update_all.pyz': {'content': 'pyz'},
            }).create_for_system_scope()
            sut, _ui = tester(config=config, file_system=file_system)

            with patch('update_all.settings_screen.subprocess.Popen') as popen:
                result = _start_detached_chip_id_extraction(sut)

            self.assertEqual('FAILURE_RBF_MISSING', result)
            popen.assert_not_called()

    def test_run_chip_id_extraction_without_update_all_relaunch___calls_linker_extract_only_and_returns_stdout(self):
        with tempfile.TemporaryDirectory() as base_path:
            config = Config(base_path=base_path, base_system_path=base_path, databases=default_databases())
            file_system = FileSystemFactory.from_state(config=config, files={
                'Scripts/.config/update_all/update_all.pyz': {'content': 'pyz'},
                'Scripts/.config/update_all/Linker.rbf': {'content': 'rbf'},
            }).create_for_system_scope()
            sut, _ui = tester(config=config, file_system=file_system)
            process = subprocess.CompletedProcess([], 0, stdout='0123456789abcdef\n', stderr='')
            pyz_path = f'{base_path}/scripts/.config/update_all/update_all.pyz'
            rbf_path = f'{base_path}/scripts/.config/update_all/linker.rbf'

            with patch('update_all.settings_screen.sys.executable', '/usr/bin/python3'), \
                    patch('update_all.settings_screen.subprocess.run', return_value=process) as run:
                result = sut._run_chip_id_extraction_without_update_all_relaunch()

            self.assertEqual('0123456789abcdef', result)
            run.assert_called_once_with(
                [
                    '/usr/bin/python3',
                    pyz_path,
                    '--chip-id-linker',
                    '--extract-only',
                    '--rbf',
                    rbf_path,
                    '--log',
                    CHIP_ID_DEBUG_LOG_PATH,
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

    def test_load_menu_entry___restores_pending_unsaved_video_mode_when_ui_engine_raises(self):
        service = _MisterVideoModeServiceStub()
        sut, _ui = tester(mister_video_mode_service=service, initialize_ui=False, ui_runtime=_ImmediateUiRuntimeStub())

        with self.assertRaisesRegex(RuntimeError, 'boom'):
            with patch('update_all.settings_screen.execute_ui_engine', side_effect=RuntimeError('boom')):
                sut._load_menu_entry('main_menu_login')

        self.assertEqual(1, service.restore_calls)

    def test_load_chip_id_result_menu___starts_link_result_with_retroaccount_menu_history(self):
        sut, _ui = tester(initialize_ui=False, ui_runtime=_ImmediateUiRuntimeStub())

        with patch('update_all.settings_screen.execute_ui_engine') as execute:
            sut.load_chip_id_result_menu()

        execute.assert_called_once()
        self.assertEqual('retroaccount_device_verification_result', execute.call_args[0][0])
        self.assertEqual(['main_menu_account', 'retroaccount_account_menu'], execute.call_args.kwargs['initial_history'])

    def test_retroaccount_attach_chip_id_to_device___when_attach_succeeds___shows_completion(self):
        config = Config(databases=default_databases(), chip_id_result='0123456789abcdef')
        retroaccount = _RetroAccountStub(attach_result=True)
        sut, ui = tester(config=config, retroaccount=retroaccount, initialize_ui=False)

        result = sut.retroaccount_attach_chip_id_to_device(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual(['0123456789abcdef'], retroaccount.attach_calls)
        self.assertEqual(1, retroaccount.mister_sync_calls)
        self.assertEqual('true', ui.get_value('retroaccount_device_verified'))
        self.assertEqual('FPGA ID linked: 0123456789abcdef', ui.get_value('retroaccount_device_verification_description'))
        self.assertEqual('Linking successful!', ui.get_value('retroaccount_device_verification_message'))
        self.assertEqual('FPGA ID: 0123456789abcdef', ui.get_value('retroaccount_verified_chip_id_message'))

    def test_retroaccount_attach_chip_id_to_device___when_attach_fails___shows_failure(self):
        config = Config(databases=default_databases(), chip_id_result='0123456789abcdef')
        retroaccount = _RetroAccountStub(attach_result=False, attach_status_code=409)
        sut, ui = tester(config=config, retroaccount=retroaccount, initialize_ui=False)

        result = sut.retroaccount_attach_chip_id_to_device(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual(['0123456789abcdef'], retroaccount.attach_calls)
        self.assertEqual(1, retroaccount.mister_sync_calls)
        self.assertEqual('false', ui.get_value('retroaccount_device_verified'))
        self.assertEqual('FPGA ID linking failed', ui.get_value('retroaccount_device_verification_description'))
        self.assertEqual('Could not link FPGA ID. Try again later.', ui.get_value('retroaccount_device_verification_message'))

    def test_retroaccount_attach_chip_id_to_device___when_result_is_not_chip_id___does_not_call_endpoint(self):
        config = Config(databases=default_databases(), chip_id_result='FAILURE_MEM_SIGBUS')
        retroaccount = _RetroAccountStub(attach_result=True)
        sut, ui = tester(config=config, retroaccount=retroaccount, initialize_ui=False)

        result = sut.retroaccount_attach_chip_id_to_device(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual([], retroaccount.attach_calls)
        self.assertEqual(0, retroaccount.mister_sync_calls)
        self.assertEqual('Could not link FPGA ID. Try again later.', ui.get_value('retroaccount_device_verification_message'))

    def test_retroaccount_device_logout___clears_live_device_verification_state(self):
        config = Config(databases=default_databases(), chip_id_result='0123456789abcdef')
        retroaccount = _RetroAccountStub(device_verified=True)
        sut, ui = tester(config=config, retroaccount=retroaccount)

        result = sut.retroaccount_device_logout(ui)

        self.assertEqual('clear_window', result)
        self.assertEqual(1, retroaccount.logout_calls)
        self.assertEqual('', config.chip_id_result)
        self.assertEqual('false', ui.get_value('retroaccount_device_verified'))
        self.assertEqual('FPGA ID not linked', ui.get_value('retroaccount_device_verification_description'))
        self.assertEqual('', ui.get_value('retroaccount_verified_chip_id_message'))
        self.assertEqual('', ui.get_value('device_label'))

    def test_load_menu_entry___starts_pending_chip_id_extraction_after_curses_exits(self):
        with tempfile.TemporaryDirectory() as base_path:
            sut, _ui = tester(initialize_ui=False, ui_runtime=_ImmediateUiRuntimeStub())
            command = ['/usr/bin/python3', '/tmp/update_all_chipid.pyz']
            startup_marker_path = f'{base_path}/worker.started'
            bootstrap_log_path = f'{base_path}/worker-bootstrap.log'
            sut._pending_chip_id_extraction = settings_screen_module._PendingChipIdExtraction(
                command=command,
                startup_marker_path=startup_marker_path,
                bootstrap_log_path=bootstrap_log_path,
            )

            with patch('update_all.settings_screen.execute_ui_engine', side_effect=SystemExit(0)), \
                    patch('update_all.settings_screen.subprocess.Popen') as popen, \
                    patch.object(sut, '_wait_for_chip_id_worker_startup', return_value=True):
                with self.assertRaises(SystemExit):
                    sut._load_menu_entry('main_menu_login')

            popen.assert_called_once()
            self.assertEqual(command, popen.call_args.args[0])
            self.assertEqual(subprocess.DEVNULL, popen.call_args.kwargs['stdin'])
            self.assertEqual(bootstrap_log_path, popen.call_args.kwargs['stdout'].name)
            self.assertEqual(subprocess.STDOUT, popen.call_args.kwargs['stderr'])
            self.assertTrue(popen.call_args.kwargs['start_new_session'])
            self.assertTrue(popen.call_args.kwargs['close_fds'])
            self.assertIsNone(sut._pending_chip_id_extraction)



def tester(config: Config = None, store: LocalStore = None, mister_video_mode_service=None, initialize_ui=True, ui_runtime=None, file_system=None, retroaccount=None, os_utils=None, retroachievements_service=None, ao_service=None, advisories_service=None, news_service=None) -> Tuple[SettingsScreen, UiContextStub]:
    ui = UiContextStub()
    config_provider = GenericProvider[Config]()
    config_provider.initialize(config or Config(databases=default_databases()))
    store_provider = GenericProvider[LocalStore]()
    store_provider.initialize(store or local_store())
    settings_screen = SettingsScreenTester(
        config_provider=config_provider,
        store_provider=store_provider,
        mister_video_mode_service=mister_video_mode_service,
        ui_runtime=ui_runtime,
        file_system=file_system,
        retroaccount=retroaccount,
        os_utils=os_utils,
        retroachievements_service=retroachievements_service,
        ao_service=ao_service,
        advisories_service=advisories_service,
        news_service=news_service,
    )
    if initialize_ui:
        settings_screen.initialize_ui(ui)
    return settings_screen, ui


_SOME_DB = 'Some/DB'


_THREE_ADVISORIES = tuple({'id': advisory_id, 'if': {'type': 'any_database_installed', 'db_ids': [_SOME_DB]}} for advisory_id in ('first', 'second', 'third'))


_ADVISORY_TURN = 'some_turn'


def _advisories_section_of(sut, ui, *advisories):
    section_factory = sut.initialize_ui(ui)
    ui.set_value(_ADVISORY_TURN, 'open')
    return section_factory.create_ui_section('advisories', {
        'ui': 'advisories',
        'turn_variable': _ADVISORY_TURN,
        'entries': [{**advisory, 'effects': [{'type': 'its_turn', 'id': advisory['id']}]} for advisory in advisories],
    }, _Interpolator({}, ui, ui.conditions))


def _advisory_in_turn(section):
    return section.process_key().chain[0].get('id')


def _store_with_acknowledged_advisories(acknowledged):
    store = local_store()
    store.set_acknowledged_advisories(list(acknowledged))
    store.mark_as_cleaned()
    return store


def _advisories_service_over(store):
    store_provider = GenericProvider[LocalStore]()
    store_provider.initialize(store)
    return AdvisoriesServiceTester(store_provider=store_provider)


_THREE_NEWS = (2026121001, 2026121002, 2026121501)


def _news_section_of(sut, ui, *news_ids):
    section_factory = sut.initialize_ui(ui)
    return section_factory.create_ui_section('news', {
        'ui': 'news',
        'entries': [{'id': news_id, 'effects': [{'type': 'its_screen', 'id': news_id}]} for news_id in news_ids],
    }, _Interpolator({}, ui, ui.conditions))


def _news_shown(section):
    return section.process_key().chain[0].get('id')


def _store_with_last_seen_news(news_id):
    store = local_store()
    store.set_last_seen_news(news_id)
    store.mark_as_cleaned()
    return store


def _news_service_over(store):
    store_provider = GenericProvider[LocalStore]()
    store_provider.initialize(store)
    return NewsServiceTester(store_provider=store_provider)


def _mister_with_installed_databases(db_ids):
    return FileSystemFactory.from_state(files={
        FILE_downloader_fingerprints_json: {'content': json.dumps({db_id: {} for db_id in db_ids})},
    }).create_for_system_scope()


def _settings_screen_on_a_mister(drawer, installed_db_ids):
    file_system = _mister_with_installed_databases(installed_db_ids)
    os_utils = SpyOsUtils()
    os_utils.execute_process_action = lambda: file_system.write_file_contents(FILE_downloader_fingerprints_json, '{}')
    config_provider = GenericProvider[Config]()
    config_provider.initialize(Config(databases=default_databases()))
    store_provider = GenericProvider[LocalStore]()
    store_provider.initialize(local_store())
    settings_screen = SettingsScreenTester(
        config_provider=config_provider,
        store_provider=store_provider,
        file_system=file_system,
        os_utils=os_utils,
        settings_screen_printer=SettingsScreenPrinterStub(factory=_DrawerFactory(drawer)),
    )
    return settings_screen, UiContextStub(), file_system


def _expanded_item(model, name):
    data = deepcopy(model['items'][name])
    expand_type(data, model['base_types'])
    return data


def _entry_of(model, menu, title):
    return next(entry for entry in model['items'][menu]['entries'] if entry.get('title') == title)


def _uninstall_screen_of(action):
    yes = action['chain'][0]['actions'][0]
    return yes['fixed'][0]


class _DrawerFactory(UiDialogDrawerFactory):
    def __init__(self, drawer):
        self._drawer = drawer

    def create_ui_dialog_drawer(self, _interpolator):
        return self._drawer


class _RecordingDrawer(UiDialogDrawer):
    def __init__(self, keys):
        self._keys = keys
        self._header = None
        self._actions = []
        self._painted_actions = []

    def start(self, data):
        self._header = data.get('header', '')
        self._actions = []

    def add_action(self, action, is_selected=False):
        self._actions.append(action)

    def paint(self):
        self._painted_actions = self._actions
        return self._keys.get(self._header, Key.NONE)

    def actions(self):
        return list(self._painted_actions)


class _RetroAchievementsServiceStub:
    def __init__(self, enable_status):
        self._enable_status = enable_status
        self.prepare_enable_calls = 0
        self.disable_calls = 0

    def prepare_enable(self):
        self.prepare_enable_calls += 1
        return self._enable_status

    def disable(self):
        self.disable_calls += 1


class _ArcadeOrganizerServiceStub:
    def __init__(self, config_exception=None, folders_exception=None):
        self._config_exception = config_exception
        self._folders_exception = folders_exception

    def make_arcade_organizer_config(self, ini_file_str: str, base_path: str, http_proxy: str = ''):
        if self._config_exception is not None:
            raise self._config_exception
        return {}

    def run_arcade_organizer_print_orgdir_folders(self, config):
        if self._folders_exception is not None:
            raise self._folders_exception
        return [], True


def chip_id_linker_file_system(config: Config, pyz: bool = True, rbf: bool = True):
    files = {}
    if pyz:
        files['Scripts/.config/update_all/update_all.pyz'] = {'content': 'pyz'}
    if rbf:
        files['Scripts/.config/update_all/Linker.rbf'] = {'content': 'rbf'}
    return FileSystemFactory.from_state(config=config, files=files).create_for_system_scope()


def _temp_zipapp_with_suffix(suffix: str, main: str = '') -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as file:
        path = file.name
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('__main__.py', main)
    return path


def _remove(*paths: str) -> None:
    for path in paths:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def _start_detached_chip_id_extraction(sut: SettingsScreen) -> str:
    result = sut._queue_detached_chip_id_extraction()
    if result == 'EXTRACTION_STARTED':
        sut._start_pending_chip_id_extraction_after_ui_shutdown()
    return result


class _MisterVideoModeServiceStub:
    def __init__(self, has_unsaved_kept_mode=False, ini_filename=None, direct_video=False, vga_scaler=False):
        self.restore_calls = 0
        self._has_unsaved_kept_mode = has_unsaved_kept_mode
        self._ini_filename = ini_filename
        self._direct_video = direct_video
        self._vga_scaler = vga_scaler

    def restore_mode_before_unsaved_keeps(self):
        self.restore_calls += 1

    def has_unsaved_kept_mode(self):
        return self._has_unsaved_kept_mode

    def unsaved_kept_mode_filename(self):
        return self._ini_filename

    def current_direct_video(self):
        return self._direct_video

    def current_vga_scaler(self):
        return self._vga_scaler


class _RetroAccountStub:
    def __init__(self, device_verified=False, attach_result=True, device_label=None, attach_status_code=200, coin_op_benefit_releases=None, jtbeta_access_state=BenefitState.CHECKING, coin_op_access_state=BenefitState.CHECKING):
        self._coin_op_benefit_releases = coin_op_benefit_releases
        self._jtbeta_access_state = jtbeta_access_state
        self._coin_op_access_state = coin_op_access_state
        self._device_verified = device_verified
        self._verified_chip_id = '0123456789abcdef' if device_verified else None
        self._device_label = device_label
        self._attach_result = attach_result
        self._attach_status_code = attach_status_code
        self.attach_calls = []
        self.mister_sync_calls = 0
        self.logout_calls = 0

    def get_login_state(self):
        return True

    def is_update_all_extras_active(self):
        return False

    def is_device_verified(self):
        return self._device_verified

    def get_verified_chip_id(self):
        return self._verified_chip_id

    def get_device_label(self):
        return self._device_label

    def update_all_extras_sync_state(self):
        return BenefitState.CHECKING

    def jtbeta_access_sync_state(self):
        return self._jtbeta_access_state

    def set_jtbeta_access_state(self, state):
        self._jtbeta_access_state = state

    def coin_op_access_sync_state(self):
        return self._coin_op_access_state

    def set_coin_op_access_state(self, state):
        self._coin_op_access_state = state

    def coin_op_benefit_releases(self):
        return self._coin_op_benefit_releases

    def set_coin_op_benefit_releases(self, releases):
        self._coin_op_benefit_releases = releases

    def attach_chip_id_to_current_device(self, chip_id):
        self.attach_calls.append(chip_id)
        if self._attach_result:
            self._device_verified = True
            self._verified_chip_id = chip_id.lower()
        return ChipIdAttachResult(self._attach_result, self._attach_status_code)

    def mister_sync(self, output):
        self.mister_sync_calls += 1

    def device_logout(self):
        self.logout_calls += 1
        self._device_verified = False
        self._verified_chip_id = None
        self._device_label = None
        return True


class _ImmediateUiRuntimeStub:
    def initialize_runtime(self, cb):
        cb()

    def update(self) -> None:
        pass

    def interrupt(self) -> None:
        pass

    def resume(self) -> None:
        pass
