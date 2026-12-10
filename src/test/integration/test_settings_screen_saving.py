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
import unittest
from pathlib import Path
from typing import Tuple
from unittest.mock import patch

from update_all.config import Config
from update_all.constants import DOWNLOADER_AJGOWANS_MANUALSDB_INI, \
    DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI, MEDIA_FAT, FILE_MiSTer_ini, FILE_lastcore_dat
from update_all.ini_repository import read_ini_contents, SEPARATE_DB_INI_FILES
from update_all.local_store import LocalStore
from update_all.other import GenericProvider, TerminalSize
from update_all.databases import db_ids_to_model_variable_pairs, all_dbs, MIRROR_ANDI_BR
from update_all.settings_screen import SettingsScreen
from update_all.store_migrator import make_new_local_store
from update_all.update_output import NoopUpdateOutput

from test.file_system_tester_state import FileSystemState
from test.ini_assertions import assertEqualIni
from test.testing_objects import downloader_ini, update_arcade_organizer_ini, default_downloader_ini_content, \
    downloader_ini_content_only_update_all_db, store_json, store_json_zip, pocket_firmware_details_json
from test.update_all_service_tester import SettingsScreenTester, UiContextStub, EnvironmentSetupTester
from test.fake_filesystem import FileSystemFactory
from test.update_all_service_tester import StoreMigratorTester


class TestSettingsScreenSaving(unittest.TestCase):

    def test_save__when_zaparoo_frontend_is_toggled_on_and_back_off___del_evicts_the_pending_add(self):
        sut, ui, _ = tester(files={
            FILE_MiSTer_ini: {'content': '[mister]\nmain=zaparoo/MiSTer_Zaparoo\n'},
        })

        ui.set_value('zaparoo_frontend_active', 'true')
        sut.mister_ini_add(ui, zaparoo_frontend_add_effect())
        ui.set_value('zaparoo_frontend_active', 'false')
        sut.mister_ini_del(ui, zaparoo_frontend_del_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([mister], [menu])', ui.get_value('needs_save_file_list'))
        self.assertEqual('', sut._file_system.read_file_contents(FILE_MiSTer_ini))

    def test_calculate_needs_save___on_no_files_setup___returns_no_downloader_ini_changes(self) -> None:
        sut, ui, state = tester()
        sut.calculate_needs_save(ui)
        self.assertEqual('', ui.get_value('needs_save_file_list'))
        self.assertEqual('false', ui.get_value('needs_save'))
        self.assertEqual(default_downloader_ini_content(), state.files[downloader_ini]['content'])

    def test_calculate_needs_save___on_empty_downloader_ini_file___returns_no_changes(self) -> None:
        sut, ui, state = tester(files={downloader_ini: {'content': ''}})
        sut.calculate_needs_save(ui)
        self.assertEqual('', ui.get_value('needs_save_file_list'))
        self.assertEqual('false', ui.get_value('needs_save'))
        assertEqualIni(self, state.files[downloader_ini]['content'], downloader_ini_content_only_update_all_db())

    def test_save___on_no_files_setup___creates_default_downloader_ini(self) -> None:
        sut, ui, fs = tester()
        sut.calculate_needs_save(ui)
        sut.save(ui)
        self.assertEqual(default_downloader_ini_content(), fs.files[downloader_ini]['content'])

    def test_calculate_needs_save___with_default_downloader_ini_and_disabled_names_txt_updater___returns_downloader_ini_changes(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('names_txt_updater', 'true')
        sut.calculate_needs_save(ui)
        self.assertEqual('  - downloader.ini', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_save___with_mirror_selected___writes_mirrored_db_urls_and_persists_the_mirror(self) -> None:
        sut, ui, state = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('mirror', MIRROR_ANDI_BR)
        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('downloader.ini', ui.get_value('needs_save_file_list'))
        self.assertIn('mirror', ui.get_value('needs_save_file_list'))
        self.assertEqual(
            all_dbs(MIRROR_ANDI_BR).MISTER_PINNED_LINUX_DISTRIBUTION_MISTER.db_url,
            read_ini_contents(state.files[downloader_ini]['content'])['distribution_mister']['db_url'],
        )
        self.assertEqual(MIRROR_ANDI_BR, sut._store_provider.get().get_mirror())

    def test_calculate_needs_save___with_coin_op_releases_changed___returns_downloader_ini_changes(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('coin_op_collection_releases', 'beta')
        sut.calculate_needs_save(ui)
        self.assertEqual('  - downloader.ini', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_save___with_coin_op_releases_set_to_alpha___writes_mister_inheritance_filter_into_its_section(self) -> None:
        sut, ui, state = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('coin_op_collection_releases', 'alpha')
        sut.calculate_needs_save(ui)
        sut.save(ui)
        self.assertEqual(
            '[MiSTer]',
            read_ini_contents(state.files[downloader_ini]['content'])[all_dbs('').COIN_OP_COLLECTION.db_id]['filter'],
        )

    def test_calculate_needs_save___when_leaving_coin_op_auto_releases_for_public___returns_only_internal_changes(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        choose_coin_op_collection_releases(ui, 'public')
        sut.calculate_needs_save(ui)
        self.assertEqual('  - Internals (coin_op_collection_releases_auto)', ui.get_value('needs_save_file_list'))

    def test_calculate_needs_save___when_choosing_coin_op_beta_releases_manually___returns_downloader_ini_and_internal_changes(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        choose_coin_op_collection_releases(ui, 'beta')
        sut.calculate_needs_save(ui)
        self.assertEqual('  - Internals (coin_op_collection_releases_auto)\n  - downloader.ini', ui.get_value('needs_save_file_list'))

    def test_save___when_choosing_coin_op_beta_releases_manually___writes_the_filter_and_stores_that_auto_is_off(self) -> None:
        sut, ui, state = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        choose_coin_op_collection_releases(ui, 'beta')
        sut.calculate_needs_save(ui)
        sut.save(ui)
        self.assertEqual(False, state.files[store_json.lower()]['json']['coin_op_collection_releases_auto'])
        self.assertEqual(
            '[MiSTer] !coinop-collection-alpha',
            read_ini_contents(state.files[downloader_ini]['content'])[all_dbs('').COIN_OP_COLLECTION.db_id]['filter'],
        )

    def test_save___when_coin_op_releases_is_not_touched___keeps_auto_on(self) -> None:
        sut, ui, state = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('autoreboot', 'true')
        sut.calculate_needs_save(ui)
        sut.save(ui)
        self.assertEqual(True, state.files[store_json.lower()]['json']['coin_op_collection_releases_auto'])

    def test_calculate_needs_save___when_turning_linux_updates_off___returns_downloader_ini_changes(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        self.assertEqual('true', ui.get_value('update_linux'))
        ui.set_value('update_linux', 'false')
        sut.calculate_needs_save(ui)
        self.assertEqual('  - downloader.ini', ui.get_value('needs_save_file_list'))

    def test_save___when_turning_linux_updates_off_and_on_again___writes_and_then_removes_update_linux_in_the_mister_section(self) -> None:
        sut, ui, state = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('update_linux', 'false')
        sut.calculate_needs_save(ui)
        sut.save(ui)
        self.assertEqual('false', read_ini_contents(state.files[downloader_ini]['content'])['mister']['update_linux'])

        ui.set_value('update_linux', 'true')
        sut.calculate_needs_save(ui)
        sut.save(ui)
        self.assertNotIn('mister', read_ini_contents(state.files[downloader_ini]['content']).sections())

    def test_calculate_needs_save___with_default_downloader_ini___returns_no_changes(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        sut.calculate_needs_save(ui)
        self.assertEqual('', ui.get_value('needs_save_file_list'))
        self.assertEqual('false', ui.get_value('needs_save'))

    def test_save__when_enabling_duke3d___writes_both_ini_sections_on_save(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('MultiDatabases/duke3d', 'true')
        sut.mister_ini_add(ui, duke3d_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([DUKE3D], [Mister_duke3d])', ui.get_value('needs_save_file_list'))
        self.assertEqual(
            '[DUKE3D]\nmain=Mister_duke3d\nvga_scaler=0\n\n[Mister_duke3d]\nmain=Mister_duke3d\nvga_scaler=0\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_enabling_nblood___writes_both_ini_sections_on_save(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('MultiDatabases/nblood', 'true')
        sut.mister_ini_add(ui, nblood_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([NBlood], [Mister_NBlood])', ui.get_value('needs_save_file_list'))
        self.assertEqual(
            '[NBlood]\nmain=Mister_NBlood\n\n[Mister_NBlood]\nmain=Mister_NBlood\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_enabling_maldita_castilla___writes_its_ini_section_on_save(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('MultiDatabases/maldita-castilla', 'true')
        sut.mister_ini_add(ui, maldita_castilla_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([Maldita Castilla])', ui.get_value('needs_save_file_list'))
        self.assertEqual(
            '[Maldita Castilla]\nmain=/media/fat/games/gmloader/platform/MiSTer_hybrid\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_duke3d_is_toggled_on_and_back_off___cancels_the_ini_addition(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('MultiDatabases/duke3d', 'true')
        sut.mister_ini_add(ui, duke3d_add_effect())
        ui.set_value('MultiDatabases/duke3d', 'false')
        sut.mister_ini_add(ui, duke3d_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertNotIn('MiSTer.ini', ui.get_value('needs_save_file_list'))
        self.assertFalse(sut._file_system.is_file(FILE_MiSTer_ini))

    def test_save__when_variable_changes_after_arming_without_firing_again___prunes_the_pending_add(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('MultiDatabases/duke3d', 'true')
        sut.mister_ini_add(ui, duke3d_add_effect())
        ui.set_value('MultiDatabases/duke3d', 'false')  # changed directly, no effect fired

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertNotIn('MiSTer.ini', ui.get_value('needs_save_file_list'))
        self.assertFalse(sut._file_system.is_file(FILE_MiSTer_ini))

    def test_mister_ini_del__when_immediate___applies_to_mister_ini_right_away_without_saving(self):
        sut, ui, _ = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            FILE_MiSTer_ini: {'content': '[DUKE3D]\nmain=Mister_duke3d\nvga_scaler=0\n\n[Mister_duke3d]\nmain=Mister_duke3d\nvga_scaler=0\n'},
        })

        ui.set_value('MultiDatabases/duke3d', 'false')  # uninstall on_success already flipped this
        sut.mister_ini_del(ui, duke3d_immediate_del_effect())

        # Applied on the spot, without any save() call.
        self.assertEqual('', sut._file_system.read_file_contents(FILE_MiSTer_ini))

        # And it is not left pending, so it does not show up as an unsaved change.
        sut.calculate_needs_save(ui)
        self.assertNotIn('MiSTer.ini', ui.get_value('needs_save_file_list'))

    def test_frontend_deletion___saved_or_immediate___clears_lastcore_only_for_zaparoo(self):
        for variable, main, keep_lastcore in (
                ('zaparoo_frontend_active', 'zaparoo/MiSTer_Zaparoo', False),
                ('degauss_frontend_active', 'degauss/MiSTer_Degauss', True),
        ):
            for immediate in (False, True):
                for section in ('mister', 'menu'):
                    with self.subTest(frontend=variable, immediate=immediate, section=section):
                        sut, ui, _ = tester(files={
                            FILE_MiSTer_ini: {'content': f'bootcore=lastcore\n[{section}]\nmain={main}\n'},
                            FILE_lastcore_dat: {'content': 'last played core'},
                        })
                        self.assertEqual('true', ui.get_value(variable))
                        ui.set_value(variable, 'false')

                        sut.mister_ini_del(ui, {
                            'type': 'mister_ini_del', 'variable': variable, 'immediate': immediate,
                            'target': {name: {'main': main} for name in ('mister', 'menu')},
                        })
                        if not immediate:
                            self.assertTrue(sut._file_system.is_file(FILE_lastcore_dat))
                            sut.save(ui)

                        self.assertEqual('bootcore=lastcore\n', sut._file_system.read_file_contents(FILE_MiSTer_ini))
                        self.assertEqual(keep_lastcore, sut._file_system.is_file(FILE_lastcore_dat))

    def test_zaparoo_frontend_addition___saved_or_immediate___keeps_lastcore(self):
        for immediate in (False, True):
            with self.subTest(immediate=immediate):
                sut, ui, _ = tester(files={
                    FILE_MiSTer_ini: {'content': 'bootcore=lastcore\n'},
                    FILE_lastcore_dat: {'content': 'last played core'},
                })
                ui.set_value('zaparoo_frontend_active', 'true')

                sut.mister_ini_add(ui, {**zaparoo_frontend_add_effect(), 'immediate': immediate})
                if not immediate:
                    sut.save(ui)

                self.assertIn('main=zaparoo/MiSTer_Zaparoo', sut._file_system.read_file_contents(FILE_MiSTer_ini))
                self.assertTrue(sut._file_system.is_file(FILE_lastcore_dat))

    def test_zaparoo_frontend_deletion___when_another_frontend_is_active___keeps_lastcore(self):
        for immediate in (False, True):
            with self.subTest(immediate=immediate):
                contents = 'bootcore=lastcore\n[mister]\nmain=degauss/MiSTer_Degauss\n'
                sut, ui, _ = tester(files={
                    FILE_MiSTer_ini: {'content': contents},
                    FILE_lastcore_dat: {'content': 'last played core'},
                })

                sut.mister_ini_del(ui, {**zaparoo_frontend_del_effect(), 'immediate': immediate})
                if not immediate:
                    sut.save(ui)

                self.assertEqual(contents, sut._file_system.read_file_contents(FILE_MiSTer_ini))
                self.assertTrue(sut._file_system.is_file(FILE_lastcore_dat))

    def test_zaparoo_frontend_deletion___when_ini_write_fails___keeps_lastcore(self):
        for immediate in (False, True):
            with self.subTest(immediate=immediate):
                contents = 'bootcore=lastcore\n[mister]\nmain=zaparoo/MiSTer_Zaparoo\n'
                sut, ui, _ = tester(files={
                    FILE_MiSTer_ini: {'content': contents},
                    FILE_lastcore_dat: {'content': 'last played core'},
                })
                ui.set_value('zaparoo_frontend_active', 'false')

                with patch.object(sut._mister_ini_repository, 'remove_mister_ini_key_from_sections', side_effect=OSError('SD card error')):
                    sut.mister_ini_del(ui, {**zaparoo_frontend_del_effect(), 'immediate': immediate})
                    if not immediate:
                        sut.save(ui)

                self.assertEqual(contents, sut._file_system.read_file_contents(FILE_MiSTer_ini))
                self.assertTrue(sut._file_system.is_file(FILE_lastcore_dat))

    def test_save__when_enabling_retroachievements_db___writes_mister_ini_on_save(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value(all_dbs('').RETROACHIEVEMENTS_DB.db_id, 'true')
        sut.mister_ini_add(ui, retroachievements_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([RA_*])', ui.get_value('needs_save_file_list'))
        self.assertEqual('[RA_*]\nmain=MiSTer_RA\n', sut._file_system.read_file_contents(FILE_MiSTer_ini))

    def test_save__when_retroachievements_db_stays_toggled_in_without_being_toggled___repairs_missing_ini_block(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value(all_dbs('').RETROACHIEVEMENTS_DB.db_id, 'true')  # no effect fired

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([RA_*])', ui.get_value('needs_save_file_list'))
        self.assertEqual('[RA_*]\nmain=MiSTer_RA\n', sut._file_system.read_file_contents(FILE_MiSTer_ini))

    def test_save__when_duke3d_stays_toggled_in_without_being_toggled___repairs_missing_ini_sections(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('MultiDatabases/duke3d', 'true')  # no effect fired

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([DUKE3D], [Mister_duke3d])', ui.get_value('needs_save_file_list'))
        self.assertEqual(
            '[DUKE3D]\nmain=Mister_duke3d\nvga_scaler=0\n\n[Mister_duke3d]\nmain=Mister_duke3d\nvga_scaler=0\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_a_mister_ini_write_fails___logs_the_error_and_applies_the_remaining_edits(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value(all_dbs('').RETROACHIEVEMENTS_DB.db_id, 'true')
        ui.set_value('MultiDatabases/duke3d', 'true')

        original = sut._mister_ini_repository.ensure_mister_ini_keys

        def flaky_ensure(section, *args, **kwargs):
            if section == 'RA_*':
                raise OSError('SD card error')
            return original(section, *args, **kwargs)

        with patch.object(sut._mister_ini_repository, 'ensure_mister_ini_keys', side_effect=flaky_ensure):
            sut.save(ui)

        self.assertEqual(
            '[DUKE3D]\nmain=Mister_duke3d\nvga_scaler=0\n\n[Mister_duke3d]\nmain=Mister_duke3d\nvga_scaler=0\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_retroachievements_db_is_disabled_but_mister_ini_block_exists___leaves_mister_ini_block(self):
        # RetroAchievements is add-only: the [RA_*] block is non-invasive, so disabling
        # the DB leaves it in place (no mister_ini_del is fired for RA).
        original = '[mister]\nfoo=bar\n\n[RA_*]\nmain=MiSTer_RA\n'
        sut, ui, _ = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            FILE_MiSTer_ini: {'content': original},
        })

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual('false', ui.get_value('needs_save'))
        self.assertNotIn('MiSTer.ini', ui.get_value('needs_save_file_list'))
        self.assertEqual(original, sut._file_system.read_file_contents(FILE_MiSTer_ini))

    def test_save__when_retroachievements_db_is_toggled_on_and_back_off___cancels_the_addition(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value(all_dbs('').RETROACHIEVEMENTS_DB.db_id, 'true')
        sut.mister_ini_add(ui, retroachievements_add_effect())
        ui.set_value(all_dbs('').RETROACHIEVEMENTS_DB.db_id, 'false')
        sut.mister_ini_add(ui, retroachievements_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertNotIn('MiSTer.ini', ui.get_value('needs_save_file_list'))
        self.assertFalse(sut._file_system.is_file(FILE_MiSTer_ini))

    def test_calculate_needs_save__when_retroachievements_and_zaparoo_change_mister_ini___shows_both_reasons(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value(all_dbs('').RETROACHIEVEMENTS_DB.db_id, 'true')
        sut.mister_ini_add(ui, retroachievements_add_effect())
        ui.set_value('zaparoo_frontend_active', 'true')
        sut.mister_ini_add(ui, zaparoo_frontend_add_effect())

        sut.calculate_needs_save(ui)

        self.assertIn('MiSTer.ini ([RA_*], [mister])', ui.get_value('needs_save_file_list'))

    def test_calculate_needs_save___when_toggling_a_manualsdb___returns_manualsdbs_ini_in_needs_save_list(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('ajgowans/manualsdb-nes', 'true')

        sut.calculate_needs_save(ui)

        self.assertEqual(f'  - {DOWNLOADER_AJGOWANS_MANUALSDB_INI}', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_save___with_multiple_manualsdbs_toggled_on___writes_expected_manualsdbs_ini_with_multiple_sections(self) -> None:
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('ajgowans/manualsdb-3do', 'true')
        ui.set_value('ajgowans/manualsdb-nes', 'true')
        ui.set_value('ajgowans/manualsdb-snes', 'true')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        matching = [p for p in fs.files if p.endswith(DOWNLOADER_AJGOWANS_MANUALSDB_INI.lower())]
        self.assertEqual(1, len(matching), f'Expected one manualsdbs ini, got: {matching}')
        parsed = read_ini_contents(fs.files[matching[0]]['content'])
        self.assertEqual(
            {'ajgowans/manualsdb-3do', 'ajgowans/manualsdb-nes', 'ajgowans/manualsdb-snes'},
            set(parsed.sections())
        )

    def test_calculate_needs_save___when_toggling_an_artworkdb___returns_artworkdb_ini_in_needs_save_list(self) -> None:
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('chipster6502/artworkdb-nes', 'true')

        sut.calculate_needs_save(ui)

        self.assertEqual(f'  - {DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI}', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_save___with_multiple_artworkdbs_toggled_on___writes_expected_artworkdb_ini(self) -> None:
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('chipster6502/artworkdb-3do', 'true')
        ui.set_value('chipster6502/artworkdb-nes', 'true')
        ui.set_value('chipster6502/artworkdb-snes', 'true')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        matching = [p for p in fs.files if p.endswith(DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI.lower())]
        self.assertEqual(1, len(matching), f'Expected one artworkdb ini, got: {matching}')
        parsed = read_ini_contents(fs.files[matching[0]]['content'])
        self.assertEqual(
            {
                'chipster6502/artworkdb-3do',
                'chipster6502/artworkdb-nes',
                'chipster6502/artworkdb-snes',
            },
            set(parsed.sections()),
        )
        self.assertEqual(
            'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_box2d.json.zip',
            parsed['chipster6502/artworkdb-nes']['db_url'],
        )

    def test_save___with_individual_artwork_styles___writes_each_style_identifier_into_its_db_url(self) -> None:
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('chipster6502/artworkdb-nes', 'true')
        ui.set_value('chipster6502/artworkdb-nes_style', 'box3d')
        ui.set_value('chipster6502/artworkdb-snes', 'true')
        ui.set_value('chipster6502/artworkdb-snes_style', 'mixrbv2')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        matching = [p for p in fs.files if p.endswith(DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI.lower())]
        parsed = read_ini_contents(fs.files[matching[0]]['content'])
        self.assertTrue(parsed['chipster6502/artworkdb-nes']['db_url'].endswith('/nes_box3d.json.zip'))
        self.assertTrue(parsed['chipster6502/artworkdb-snes']['db_url'].endswith('/snes_mixrbv2.json.zip'))
        saved_store = json.loads(fs.files[store_json.lower()]['content'])
        self.assertEqual('box3d', saved_store['chipster6502_artwork_db_styles']['chipster6502/artworkdb-nes'])
        self.assertEqual('mixrbv2', saved_store['chipster6502_artwork_db_styles']['chipster6502/artworkdb-snes'])

    def test_calculate_needs_save___when_active_artwork_style_changes___includes_artwork_ini(self) -> None:
        artwork_contents = (
            '[chipster6502/artworkdb-nes]\n'
            'db_url = https://raw.githubusercontent.com/chipster6502/'
            'artworkdb-nintendo-consoles/db/nes_box3d.json.zip\n'
        )
        sut, ui, _ = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            f'{MEDIA_FAT}/{DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI}': {'content': artwork_contents},
        })
        self.assertEqual('box3d', ui.get_value('chipster6502/artworkdb-nes_style'))
        ui.set_value('chipster6502/artworkdb-nes_style', 'mixrbv2')

        sut.calculate_needs_save(ui)

        self.assertIn(DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI, ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_save___with_screenshots_and_titles_toggled_on___writes_their_pack_urls_next_to_the_styled_box_art(self) -> None:
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('chipster6502/artworkdb-nes', 'true')
        ui.set_value('chipster6502/artworkdb-nes_style', 'box3d')
        ui.set_value('chipster6502/artworkdb-nes-screenshots', 'true')
        ui.set_value('chipster6502/artworkdb-snes-titles', 'true')

        sut.calculate_needs_save(ui)
        self.assertIn(f'  - {DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI}', ui.get_value('needs_save_file_list'))
        sut.save(ui)

        matching = [p for p in fs.files if p.endswith(DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI.lower())]
        self.assertEqual(1, len(matching), f'Expected one artworkdb ini, got: {matching}')
        parsed = read_ini_contents(fs.files[matching[0]]['content'])
        self.assertEqual(
            {
                'chipster6502/artworkdb-nes': 'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_box3d.json.zip',
                'chipster6502/artworkdb-nes-screenshots': 'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_snap.json.zip',
                'chipster6502/artworkdb-snes-titles': 'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/snes_title.json.zip',
            },
            {section: parsed[section]['db_url'] for section in parsed.sections()},
        )
        saved_store = json.loads(fs.files[store_json.lower()]['content'])
        self.assertNotIn('chipster6502/artworkdb-nes-screenshots', saved_store['chipster6502_artwork_db_styles'])

    def test_save___after_select_all_screenshots___stores_the_screenshots_selector_only(self) -> None:
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        sut.select_all_chipster6502_artwork_pack_dbs(ui, {'pack': 'screenshots', 'action': 'toggle'})
        sut.calculate_needs_save(ui)
        sut.save(ui)

        saved_store = json.loads(fs.files[store_json.lower()]['content'])
        self.assertEqual(True, saved_store['chipster6502_artwork_screenshots_dbs_general_selector'])
        self.assertEqual(False, saved_store['chipster6502_artwork_titles_dbs_general_selector'])
        self.assertEqual(False, saved_store['chipster6502_artwork_dbs_general_selector'])
        matching = [p for p in fs.files if p.endswith(DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI.lower())]
        parsed = read_ini_contents(fs.files[matching[0]]['content'])
        self.assertEqual(39, len(parsed.sections()))
        self.assertTrue(all(section.endswith('-screenshots') for section in parsed.sections()))

    def test_save___after_select_all_for_every_kind___writes_every_artwork_db_and_stores_each_selector(self) -> None:
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        sut.select_all_chipster6502_artwork_kinds(ui, {'action': 'toggle'})
        sut.calculate_needs_save(ui)
        sut.save(ui)

        saved_store = json.loads(fs.files[store_json.lower()]['content'])
        self.assertEqual(True, saved_store['chipster6502_artwork_dbs_general_selector'])
        self.assertEqual(True, saved_store['chipster6502_artwork_screenshots_dbs_general_selector'])
        self.assertEqual(True, saved_store['chipster6502_artwork_titles_dbs_general_selector'])
        self.assertNotIn('chipster6502_artwork_kinds_general_selector', saved_store)
        matching = [p for p in fs.files if p.endswith(DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI.lower())]
        self.assertEqual(117, len(read_ini_contents(fs.files[matching[0]]['content']).sections()))

    def test_calculate_needs_save___with_active_screenshots_and_a_changed_default_style___only_lists_box_art_changes(self) -> None:
        artwork_contents = (
            '[chipster6502/artworkdb-nes-screenshots]\n'
            'db_url = https://raw.githubusercontent.com/chipster6502/'
            'artworkdb-nintendo-consoles/db/nes_snap.json.zip\n'
        )
        sut, ui, _ = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            f'{MEDIA_FAT}/{DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI}': {'content': artwork_contents},
        })
        self.assertEqual('true', ui.get_value('chipster6502/artworkdb-nes-screenshots'))
        ui.set_value('chipster6502_artwork_default_style', 'box3d')

        sut.calculate_needs_save(ui)

        self.assertNotIn(DOWNLOADER_CHIPSTER6502_ARTWORKDB_INI, ui.get_value('needs_save_file_list'))

    def test_save___remembers_an_individual_style_for_a_disabled_artwork_database(self) -> None:
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        sut.set_chipster6502_artwork_db_style(ui, {
            'target': 'chipster6502/artworkdb-nes_style',
            'style': 'box2d',
        })

        sut.calculate_needs_save(ui)
        sut.save(ui)

        saved_store = json.loads(fs.files[store_json.lower()]['content'])
        self.assertEqual(
            'box2d',
            saved_store['chipster6502_artwork_db_styles']['chipster6502/artworkdb-nes'],
        )

    def test_calculate_needs_save___with_removed_database_in_downloader___returns_downloader_ini_changes(self):
        sut, ui, _ = tester(files={
            downloader_ini: {'content': Path('test/fixtures/downloader_ini/bug_names_txt_updater_disabled_downloader.ini').read_text()}
        })
        sut.calculate_needs_save(ui)
        self.assertEqual('  - downloader.ini', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_calculate_needs_save___with_arcade_organized_toggled___returns_arcade_organizer_ini_changes(self):
        sut, ui, state = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('arcade_organizer', str(not Config().arcade_organizer).lower())
        sut.calculate_needs_save(ui)
        self.assertEqual(state.files[downloader_ini]['content'], default_downloader_ini_content())
        self.assertEqual('  - update_arcade-organizer.ini', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_calculate_needs_save___with_ao_region_disabled_and_names_txt_disabled___returns_downloader_and_arcade_organizer_ini_changes(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('arcade_organizer_region_dir', 'false')
        ui.set_value('names_txt_updater', 'true')
        sut.calculate_needs_save(ui)
        self.assertEqual('  - downloader.ini\n  - update_arcade-organizer.ini', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_calculate_needs_save___on_complete_ao_with_arcade_organizer_changes___returns_arcade_organizer_changes(self):
        sut, ui, fs = tester(files={
            update_arcade_organizer_ini: {'content': Path('test/fixtures/update_arcade-organizer_ini/complete_ao.ini').read_text()},
            pocket_firmware_details_json: {'content': Path('test/fixtures/pocket_firmware_details_json/standard.json').read_text()}
        })

        ui.set_value('arcade_organizer', 'true')
        ui.set_value('arcade_organizer_topdir', 'core')

        sut.calculate_needs_save(ui)

        self.assertIn(Path(update_arcade_organizer_ini).name, ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_save___on_complete_ao_with_arcade_organizer_changes_but_deactivated___writes_expected_arcade_organizer_ini(self):
        sut, ui, fs = tester(files={
            update_arcade_organizer_ini: {'content': Path('test/fixtures/update_arcade-organizer_ini/complete_ao.ini').read_text()}
        })

        ui.set_value('arcade_organizer_topdir', 'core')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual(Path('test/fixtures/update_arcade-organizer_ini/disabled_topdir_core_ao.ini').read_text(), fs.files[update_arcade_organizer_ini.lower()]['content'])

    def test_save___on_complete_ao_with_arcade_organizer_changes___writes_expected_arcade_organizer_ini(self):
        sut, ui, fs = tester(files={
            update_arcade_organizer_ini: {'content': Path('test/fixtures/update_arcade-organizer_ini/complete_ao.ini').read_text()}
        })

        ui.set_value('arcade_organizer', 'true')
        ui.set_value('arcade_organizer_topdir', 'core')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual(Path('test/fixtures/update_arcade-organizer_ini/enabled_topdir_core_ao.ini').read_text(), fs.files[update_arcade_organizer_ini.lower()]['content'])

    def test_calculate_needs_save__when_selecting_wizzo_mrext___returns_changes_on_downloader_ini(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('mrext/all', 'true')

        sut.calculate_needs_save(ui)

        self.assertEqual('  - downloader.ini', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_save___on_default_downloader_ini_with_all_dbs_selected___writes_big_downloader_ini_matching_amount_of_dbs(self):
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        for variable, _ in db_ids_to_model_variable_pairs():
            ui.set_value(variable, 'true')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        ini_sections = len(read_ini_contents(fs.files[downloader_ini.lower()]['content']).sections())
        self.assertEqual(len(db_ids_to_model_variable_pairs()) - len(SEPARATE_DB_INI_FILES), ini_sections)
        self.assertGreaterEqual(ini_sections, 10)

    def test_save__when_disabling_autoreboot___writes_changes_on_local_store(self):
        self.assertStoreBooleanTransition('autoreboot', True)

    def test_save__when_enabling_pocket_firmware_update___writes_changes_on_local_store(self):
        self.assertStoreBooleanTransition('pocket_firmware_update', False)

    def test_save__when_enabling_pocket_backup___writes_changes_on_local_store(self):
        self.assertStoreBooleanTransition('pocket_backup', False)

    def test_calculate_needs_save__when_turning_the_advisories_off___returns_internal_change(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('advisories_enabled', 'false')

        sut.calculate_needs_save(ui)

        self.assertEqual('  - Internals (advisories)', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_calculate_needs_save__when_turning_the_advisories_off_and_back_on___returns_no_changes(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('advisories_enabled', 'false')
        sut.calculate_needs_save(ui)
        ui.set_value('advisories_enabled', 'true')

        sut.calculate_needs_save(ui)

        self.assertEqual('', ui.get_value('needs_save_file_list'))
        self.assertEqual('false', ui.get_value('needs_save'))

    def test_save__when_turning_the_advisories_off_and_back_on___writes_that_on_local_store_with_the_closed_ones_as_they_were(self):
        store = make_new_local_store(StoreMigratorTester())
        store['advisories'] = {'ack': ['some_advisory'], 'enabled': True}
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}, store_json: {'content': json.dumps(store)}})

        saved = []
        for value in ('false', 'true'):
            ui.set_value('advisories_enabled', value)
            sut.calculate_needs_save(ui)
            sut.save(ui)
            saved.append(json.loads(fs.files[store_json.lower()]['content'])['advisories'])

        self.assertEqual([{'ack': ['some_advisory'], 'enabled': False}, {'ack': ['some_advisory'], 'enabled': True}], saved)

    def test_save__without_touching_the_advisories___leaves_them_in_the_local_store_as_they_were(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = make_new_local_store(StoreMigratorTester())
                store['advisories'] = {'ack': ['some_advisory'], 'enabled': enabled}
                sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}, store_json: {'content': json.dumps(store)}})

                ui.set_value('autoreboot', 'false')
                sut.calculate_needs_save(ui)
                sut.save(ui)

                saved = json.loads(fs.files[store_json.lower()]['content'])
                self.assertEqual(({'ack': ['some_advisory'], 'enabled': enabled}, False), (saved['advisories'], saved['autoreboot']))

    def test_calculate_needs_save__when_turning_the_news_off___returns_internal_change(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('news_enabled', 'false')

        sut.calculate_needs_save(ui)

        self.assertEqual('  - Internals (news)', ui.get_value('needs_save_file_list'))
        self.assertEqual('true', ui.get_value('needs_save'))

    def test_calculate_needs_save__when_turning_the_news_off_and_back_on___returns_no_changes(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('news_enabled', 'false')
        sut.calculate_needs_save(ui)
        ui.set_value('news_enabled', 'true')

        sut.calculate_needs_save(ui)

        self.assertEqual('', ui.get_value('needs_save_file_list'))
        self.assertEqual('false', ui.get_value('needs_save'))

    def test_calculate_needs_save__when_turning_the_advisories_and_the_news_off___returns_an_internal_change_for_each(self):
        sut, ui, _ = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})
        ui.set_value('advisories_enabled', 'false')
        ui.set_value('news_enabled', 'false')

        sut.calculate_needs_save(ui)

        # The store tells its changed fields in no particular order.
        self.assertIn(ui.get_value('needs_save_file_list'), ('  - Internals (advisories, news)', '  - Internals (news, advisories)'))

    def test_save__when_turning_the_news_off_and_back_on___writes_that_on_local_store_with_the_last_news_seen_and_the_advisories_as_they_were(self):
        store = make_new_local_store(StoreMigratorTester())
        store['news'] = {'seen': 2026121002, 'enabled': True}
        store['advisories'] = {'ack': ['some_advisory'], 'enabled': True}
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}, store_json: {'content': json.dumps(store)}})

        saved = []
        for value in ('false', 'true'):
            ui.set_value('news_enabled', value)
            sut.calculate_needs_save(ui)
            sut.save(ui)
            saved.append(json.loads(fs.files[store_json.lower()]['content']))

        self.assertEqual([{'seen': 2026121002, 'enabled': False}, {'seen': 2026121002, 'enabled': True}], [store['news'] for store in saved])
        self.assertEqual([{'ack': ['some_advisory'], 'enabled': True}] * 2, [store['advisories'] for store in saved])

    def test_save__when_turning_the_advisories_off___leaves_the_news_in_the_local_store_as_they_were(self):
        for news_enabled in (True, False):
            with self.subTest(news_enabled=news_enabled):
                store = make_new_local_store(StoreMigratorTester())
                store['news'] = {'seen': 2026121002, 'enabled': news_enabled}
                sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}, store_json: {'content': json.dumps(store)}})

                ui.set_value('advisories_enabled', 'false')
                sut.calculate_needs_save(ui)
                sut.save(ui)

                saved = json.loads(fs.files[store_json.lower()]['content'])
                self.assertEqual(({'seen': 2026121002, 'enabled': news_enabled}, False), (saved['news'], saved['advisories']['enabled']))

    def test_save__without_touching_the_news___leaves_them_in_the_local_store_as_they_were(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = make_new_local_store(StoreMigratorTester())
                store['news'] = {'seen': 2026121002, 'enabled': enabled}
                sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}, store_json: {'content': json.dumps(store)}})

                ui.set_value('autoreboot', 'false')
                sut.calculate_needs_save(ui)
                sut.save(ui)

                saved = json.loads(fs.files[store_json.lower()]['content'])
                self.assertEqual(({'seen': 2026121002, 'enabled': enabled}, False), (saved['news'], saved['autoreboot']))

    def test_calculate_needs_save__when_disabling_jt_private_releases_with_mister_filter___returns_downloader_ini_and_internal_changes(self):
        sut, ui, _fs = tester(files={downloader_ini: {'content': Path('test/fixtures/downloader_ini/just_jtcores_with_mister_inheritance.ini').read_text()}})

        self.assertEqual('true', ui.get_value('download_beta_cores'))
        toggle_jt_private_releases(ui)

        sut.calculate_needs_save(ui)

        self.assertEqual('  - Internals (jtcores_private_releases_auto)\n  - downloader.ini', ui.get_value('needs_save_file_list'))

    def test_save__when_disabling_jt_private_releases_with_mister_filter___removes_jtcores_filter(self):
        sut, ui, fs = tester(files={downloader_ini: {'content': Path('test/fixtures/downloader_ini/just_jtcores_with_mister_inheritance.ini').read_text()}})

        self.assertEqual('true', ui.get_value('download_beta_cores'))
        toggle_jt_private_releases(ui)

        sut.save(ui)

        assertEqualIni(self, 'test/fixtures/downloader_ini/just_jtcores.ini', fs.files[downloader_ini.lower()]['content'])

    def test_save__when_disabling_jt_private_releases___stores_the_choice_and_turns_auto_off(self):
        sut, ui, fs = tester(files={downloader_ini: {'content': Path('test/fixtures/downloader_ini/just_jtpremium.ini').read_text()}})

        self.assertEqual('true', ui.get_value('download_beta_cores'))
        toggle_jt_private_releases(ui)

        sut.save(ui)

        self.assertEqual(False, fs.files[store_json.lower()]['json']['download_beta_cores'])
        self.assertEqual(False, fs.files[store_json.lower()]['json']['jtcores_private_releases_auto'])

    def test_save__when_enabling_jt_private_releases___stores_the_choice(self):
        sut, ui, fs = tester(files={downloader_ini: {'content': Path('test/fixtures/downloader_ini/just_jtcores.ini').read_text()}})

        self.assertEqual('false', ui.get_value('download_beta_cores'))
        toggle_jt_private_releases(ui)

        sut.save(ui)

        self.assertEqual(True, fs.files[store_json.lower()]['json']['download_beta_cores'])
        self.assertEqual(False, fs.files[store_json.lower()]['json']['jtcores_private_releases_auto'])

    def test_save__when_jt_private_releases_is_not_toggled___keeps_auto_on(self):
        sut, ui, fs = tester(files={downloader_ini: {'content': Path('test/fixtures/downloader_ini/just_jtpremium.ini').read_text()}})

        ui.set_value('autoreboot', 'true')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual(True, fs.files[store_json.lower()]['json']['jtcores_private_releases_auto'])
        self.assertEqual(False, fs.files[store_json.lower()]['json']['download_beta_cores'])

    def test_calculate_needs_save__when_jt_private_releases_toggled_while_jtcores_is_disabled___returns_internal_change(self):
        sut, ui, _fs = tester(files=files_with_jtcores_disabled_and_private_releases_chosen())

        self.assertEqual('true', ui.get_value('download_beta_cores'))
        toggle_jt_private_releases(ui)

        sut.calculate_needs_save(ui)

        self.assertEqual('  - Internals (download_beta_cores)', ui.get_value('needs_save_file_list'))

    def test_save__when_jt_private_releases_toggled_while_jtcores_is_disabled___writes_changes_on_local_store(self):
        sut, ui, fs = tester(files=files_with_jtcores_disabled_and_private_releases_chosen())

        toggle_jt_private_releases(ui)

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual(False, fs.files[store_json.lower()]['json']['download_beta_cores'])

    def test_initialize_ui__when_jtcores_is_disabled_and_the_user_never_chose___ignores_the_leftover_store_value(self):
        local_store = make_new_local_store(StoreMigratorTester())
        local_store['download_beta_cores'] = True
        _sut, ui, _fs = tester(files={
            downloader_ini: {'content': downloader_ini_content_only_update_all_db()},
            store_json: {'content': json.dumps(local_store)},
        })

        self.assertEqual('false', ui.get_value('download_beta_cores'))

    def test_calculate_needs_save__when_jtcores_is_disabled_and_nothing_is_touched___returns_no_changes(self):
        sut, ui, _fs = tester(files=files_with_jtcores_disabled_and_private_releases_chosen())

        sut.calculate_needs_save(ui)

        self.assertEqual('', ui.get_value('needs_save_file_list'))

    def test_save__when_zaparoo_frontend_active_is_unchanged_false_and_missing___keeps_it_missing_from_local_store(self):
        sut, ui, fs = tester()

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual('false', ui.get_value('needs_save'))
        self.assertNotIn('zaparoo_frontend_active', fs.files[store_json.lower()]['json'])
        self.assertFalse(sut._file_system.is_file(FILE_MiSTer_ini))

    def test_save__when_enabling_zaparoo_frontend_active___writes_mister_ini_without_store_field(self):
        sut, ui, fs = tester()

        ui.set_value('zaparoo_frontend_active', 'true')
        sut.mister_ini_add(ui, zaparoo_frontend_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual('true', ui.get_value('needs_save'))
        self.assertIn('MiSTer.ini ([mister])', ui.get_value('needs_save_file_list'))
        self.assertNotIn('zaparoo_frontend_active', fs.files[store_json.lower()]['json'])
        self.assertEqual(
            '[mister]\nmain=zaparoo/MiSTer_Zaparoo\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_enabling_degauss_frontend_active___writes_mister_ini_without_store_field(self):
        sut, ui, fs = tester()

        ui.set_value('degauss_frontend_active', 'true')
        sut.mister_ini_add(ui, degauss_frontend_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual('true', ui.get_value('needs_save'))
        self.assertIn('MiSTer.ini ([mister])', ui.get_value('needs_save_file_list'))
        self.assertNotIn('degauss_frontend_active', fs.files[store_json.lower()]['json'])
        self.assertEqual(
            '[mister]\nmain=degauss/MiSTer_Degauss\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_switching_from_zaparoo_to_degauss_frontend___replaces_main_and_drops_stale_menu_entry(self):
        sut, ui, _ = tester(files={
            FILE_MiSTer_ini: {'content': '[mister]\nmain=zaparoo/MiSTer_Zaparoo\nfoo=bar\n[menu]\nmain=zaparoo/MiSTer_Zaparoo\n'},
        })
        self.assertEqual('true', ui.get_value('zaparoo_frontend_active'))
        self.assertEqual('false', ui.get_value('degauss_frontend_active'))

        ui.set_value('zaparoo_frontend_active', 'false')
        sut.mister_ini_del(ui, zaparoo_frontend_del_effect())
        ui.set_value('degauss_frontend_active', 'true')
        sut.mister_ini_add(ui, degauss_frontend_add_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([mister], [menu])', ui.get_value('needs_save_file_list'))
        self.assertEqual(
            '[mister]\nfoo=bar\nmain=degauss/MiSTer_Degauss\n',
            sut._file_system.read_file_contents(FILE_MiSTer_ini),
        )

    def test_save__when_zaparoo_frontend_active_was_stored_but_missing_from_mister_ini___ignores_store_field(self):
        local_store = make_new_local_store(StoreMigratorTester())
        local_store['zaparoo_frontend_active'] = True
        sut, ui, fs = tester(files={
            store_json: {'content': json.dumps(local_store)},
        })

        self.assertEqual('false', ui.get_value('zaparoo_frontend_active'))

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual('false', ui.get_value('needs_save'))
        self.assertEqual(True, fs.files[store_json.lower()]['json']['zaparoo_frontend_active'])
        self.assertFalse(sut._file_system.is_file(FILE_MiSTer_ini))

    def test_save__when_toggling_zaparoo_frontend_active_to_false_without_mister_ini_main___does_not_save(self):
        sut, ui, fs = tester()

        ui.set_value('zaparoo_frontend_active', 'false')
        sut.mister_ini_del(ui, zaparoo_frontend_del_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual('false', ui.get_value('needs_save'))
        self.assertNotIn('zaparoo_frontend_active', fs.files[store_json.lower()]['json'])

    def test_save__when_disabling_existing_zaparoo_frontend_active___removes_mister_ini_without_store_field(self):
        sut, ui, fs = tester(files={
            FILE_MiSTer_ini: {'content': '[mister]\nmain=zaparoo/MiSTer_Zaparoo\nfoo=bar\n'},
        })

        ui.set_value('zaparoo_frontend_active', 'false')
        sut.mister_ini_del(ui, zaparoo_frontend_del_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([mister], [menu])', ui.get_value('needs_save_file_list'))
        self.assertNotIn('zaparoo_frontend_active', fs.files[store_json.lower()]['json'])
        self.assertEqual('[mister]\nfoo=bar\n', sut._file_system.read_file_contents(FILE_MiSTer_ini))

    def test_save__when_disabling_existing_zaparoo_frontend_active_in_menu_section___removes_mister_ini(self):
        sut, ui, _ = tester(files={
            FILE_MiSTer_ini: {'content': '[menu]\nmain=zaparoo/MiSTer_Zaparoo\nvideo_mode=8\n'},
        })

        self.assertEqual('true', ui.get_value('zaparoo_frontend_active'))

        ui.set_value('zaparoo_frontend_active', 'false')
        sut.mister_ini_del(ui, zaparoo_frontend_del_effect())

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('MiSTer.ini ([mister], [menu])', ui.get_value('needs_save_file_list'))
        self.assertEqual('[menu]\nvideo_mode=8\n', sut._file_system.read_file_contents(FILE_MiSTer_ini))

    def test_calculate_needs_save__when_zaparoo_frontend_active_in_menu_section_and_ui_stays_enabled___does_not_save(self):
        sut, ui, _ = tester(files={
            FILE_MiSTer_ini: {'content': '[menu]\nmain=zaparoo/MiSTer_Zaparoo\nvideo_mode=8\n'},
        })

        self.assertEqual('true', ui.get_value('zaparoo_frontend_active'))

        sut.calculate_needs_save(ui)

        self.assertNotIn('MiSTer.ini', ui.get_value('needs_save_file_list'))

    def assertStoreBooleanTransition(self, field: str, initial_value: bool) -> None:
        sut, ui, fs = tester()

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual(initial_value, fs.files[store_json.lower()]['json'][field])

        ui.set_value(field, str(not initial_value))

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual(not initial_value, fs.files[store_json.lower()]['json'][field])

    def test_save__when_selecting_theme___writes_changes_on_local_store(self):
        sut, ui, fs = tester(files={downloader_ini: {'content': default_downloader_ini_content()}})

        ui.set_value('ui_theme', 'Cyan Night')

        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertEqual('Cyan Night', fs.files[store_json.lower()]['json']['theme'])

    def test_save___after_loading_from_store_json_zip___keeps_same_non_default_value_on_new_store_json_file(self):
        local_store = make_new_local_store(StoreMigratorTester())
        default_theme = local_store['theme']
        local_store['theme'] = 'Cyan Night'
        self.assertNotEqual(default_theme, local_store['theme'])

        sut, ui, fs = tester(files={store_json_zip: {'unzipped_json': local_store}})
        sut.save(ui)

        self.assertEqual('Cyan Night', fs.files[store_json.lower()]['json']['theme'])

    def test_initialize_ui___with_db_living_only_in_downloader_folder_ini___shows_it_as_enabled(self):
        sut, ui, _ = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            f'{MEDIA_FAT}/downloader/dropins.ini': {'content': f'[llapi_folder]\ndb_url = {all_dbs("").LLAPI_FOLDER.db_url}\n'},
        })

        self.assertEqual('true', ui.get_value('llapi_updater'))

    def test_save__when_disabling_db_living_only_in_downloader_folder_ini___strips_it_from_that_file_not_downloader_ini(self):
        extra_path = f'{MEDIA_FAT}/downloader/dropins.ini'
        sut, ui, fs = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            extra_path: {'content': f'[llapi_folder]\ndb_url = {all_dbs("").LLAPI_FOLDER.db_url}\n'},
        })

        ui.set_value('llapi_updater', 'false')
        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn('downloader/dropins.ini', ui.get_value('needs_save_file_list'))
        self.assertNotIn(extra_path.lower(), fs.files)
        self.assertNotIn('llapi_folder', read_ini_contents(fs.files[downloader_ini.lower()]['content']).sections())
        self.assertNotIn('llapi_folder', sut._config_provider.get().database_sources)

    def test_save__when_extra_db_is_disabled_then_reenabled_in_same_session___adds_it_to_downloader_ini(self):
        extra_path = f'{MEDIA_FAT}/downloader/dropins.ini'
        sut, ui, fs = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            extra_path: {'content': f'[llapi_folder]\ndb_url = {all_dbs("").LLAPI_FOLDER.db_url}\n'},
        })

        ui.set_value('llapi_updater', 'false')
        sut.save(ui)
        self.assertNotIn(extra_path.lower(), fs.files)

        ui.set_value('llapi_updater', 'true')
        sut.calculate_needs_save(ui)
        self.assertIn('downloader.ini', ui.get_value('needs_save_file_list'))
        sut.save(ui)

        downloader_sections = read_ini_contents(fs.files[downloader_ini.lower()]['content']).sections()
        self.assertIn('llapi_folder', downloader_sections)
        self.assertNotIn('llapi_folder', sut._config_provider.get().database_sources)

    def test_save__when_disabling_db_in_nested_file_with_canonical_basename___removes_nested_file(self):
        extra_path = f'{MEDIA_FAT}/downloader/{DOWNLOADER_AJGOWANS_MANUALSDB_INI}'
        sut, ui, fs = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            extra_path: {'content': f'[llapi_folder]\ndb_url = {all_dbs("").LLAPI_FOLDER.db_url}\n'},
        })

        self.assertEqual('true', ui.get_value('llapi_updater'))
        ui.set_value('llapi_updater', 'false')
        sut.calculate_needs_save(ui)
        sut.save(ui)

        self.assertIn(f'downloader/{DOWNLOADER_AJGOWANS_MANUALSDB_INI}', ui.get_value('needs_save_file_list'))
        self.assertNotIn(extra_path.lower(), fs.files)
        self.assertNotIn('llapi_folder', sut._config_provider.get().database_sources)

    def test_save__when_db_lives_in_extra_downloader_underscore_ini_and_stays_enabled___is_not_duplicated_into_downloader_ini(self):
        extra_path = f'{MEDIA_FAT}/downloader_custom.ini'
        original_extra_content = f'[llapi_folder]\ndb_url = {all_dbs("").LLAPI_FOLDER.db_url}\n'
        sut, ui, fs = tester(files={
            downloader_ini: {'content': default_downloader_ini_content()},
            extra_path: {'content': original_extra_content},
        })

        self.assertEqual('true', ui.get_value('llapi_updater'))

        ui.set_value('mrext/all', 'true')  # unrelated change to force a save while llapi stays enabled
        sut.save(ui)

        downloader_sections = read_ini_contents(fs.files[downloader_ini.lower()]['content']).sections()
        self.assertNotIn('llapi_folder', downloader_sections)
        self.assertIn('mrext/all', downloader_sections)
        self.assertEqual(original_extra_content, fs.files[extra_path.lower()]['content'])

def duke3d_add_effect():
    # Declared exactly as in the settings screen model.
    return {"type": "mister_ini_add", "variable": "MultiDatabases/duke3d",
            "target": {"DUKE3D": {"main": "Mister_duke3d", "vga_scaler": "0"},
                       "Mister_duke3d": {"main": "Mister_duke3d", "vga_scaler": "0"}}}


def duke3d_immediate_del_effect():
    # Declared exactly as in the settings screen model's uninstall on_success chain.
    return {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/duke3d",
            "target": {"DUKE3D": {"main": "Mister_duke3d", "vga_scaler": "0"},
                       "Mister_duke3d": {"main": "Mister_duke3d", "vga_scaler": "0"}}}


def nblood_add_effect():
    # Declared exactly as in the settings screen model.
    return {"type": "mister_ini_add", "variable": "MultiDatabases/nblood",
            "target": {"NBlood": {"main": "Mister_NBlood"},
                       "Mister_NBlood": {"main": "Mister_NBlood"}}}


def maldita_castilla_add_effect():
    # Declared exactly as in the settings screen model.
    return {"type": "mister_ini_add", "variable": "MultiDatabases/maldita-castilla",
            "target": {"Maldita Castilla": {
                "main": "/media/fat/games/gmloader/platform/MiSTer_hybrid",
            }}}


def retroachievements_add_effect():
    # Declared exactly as in the settings screen model.
    return {"type": "mister_ini_add", "variable": "theypsilon/RetroAchievementsDB_MiSTer",
            "target": {"RA_*": {"main": "MiSTer_RA"}}}


def zaparoo_frontend_add_effect():
    # Declared exactly as in the settings screen model.
    return {"type": "mister_ini_add", "variable": "zaparoo_frontend_active",
            "target": {"mister": {"main": "zaparoo/MiSTer_Zaparoo"}}}


def zaparoo_frontend_del_effect():
    # Declared exactly as in the settings screen model.
    return {"type": "mister_ini_del", "variable": "zaparoo_frontend_active",
            "target": {"mister": {"main": "zaparoo/MiSTer_Zaparoo"},
                       "menu": {"main": "zaparoo/MiSTer_Zaparoo"}}}


def degauss_frontend_add_effect():
    # Declared exactly as in the settings screen model.
    return {"type": "mister_ini_add", "variable": "degauss_frontend_active",
            "target": {"mister": {"main": "degauss/MiSTer_Degauss"}}}


def choose_coin_op_collection_releases(ui: UiContextStub, releases: str) -> None:
    """What the Settings Screen model does when the user rotates the Coin-Op Releases entry away from Auto."""
    ui.set_value('coin_op_collection_releases_auto', 'false')
    ui.set_value('coin_op_collection_releases', releases)


def toggle_jt_private_releases(ui: UiContextStub) -> None:
    """What the Settings Screen model does when the user hits the Install Private Releases entry."""
    ui.set_value('download_beta_cores', 'false' if ui.get_value('download_beta_cores') == 'true' else 'true')
    ui.set_value('jtcores_private_releases_auto', 'false')


def files_with_jtcores_disabled_and_private_releases_chosen() -> dict:
    local_store = make_new_local_store(StoreMigratorTester())
    local_store['download_beta_cores'] = True
    local_store['jtcores_private_releases_auto'] = False
    return {
        downloader_ini: {'content': downloader_ini_content_only_update_all_db()},
        store_json: {'content': json.dumps(local_store)},
    }


def tester(files=None) -> Tuple[SettingsScreen, UiContextStub, FileSystemState]:
    ui = UiContextStub()
    state = FileSystemState(files=files)
    config_provider = GenericProvider[Config]()
    store_provider = GenericProvider[LocalStore]()
    file_system = FileSystemFactory(state=state).create_for_system_scope()
    EnvironmentSetupTester(file_system=file_system, config_provider=config_provider, store_provider=store_provider).setup_environment(TerminalSize(columns=80, lines=40), NoopUpdateOutput())
    settings_screen = SettingsScreenTester(config_provider=config_provider, store_provider=store_provider, file_system=file_system)
    settings_screen.initialize_ui(ui)

    return settings_screen, ui, state
