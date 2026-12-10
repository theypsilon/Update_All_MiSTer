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

from test.fake_filesystem import FileSystemFactory
from test.file_system_tester_state import FileSystemState
from test.spy_os_utils import SpyOsUtils
from test.testing_objects import downloader_ini, ini_with_db_ids, store_json
from test.update_all_service_tester import SettingsScreenTester, SettingsScreenPrinterStub, EnvironmentSetupTester, \
    LocalRepositoryTester
from update_all.config import Config
from update_all.constants import FILE_downloader_fingerprints_json
from update_all.databases import ALL_DB_IDS, DB_ID_DISTRIBUTION_MISTER
from update_all.downloader_ini_document import DownloaderIniDocument
from update_all.local_store import LocalStore
from update_all.other import GenericProvider, TerminalSize
from update_all.settings_screen_model import settings_screen_model, _advisories_section, _news_section
from update_all.ui_engine import UiRuntime
from update_all.ui_engine_dialog_application import UiDialogDrawer, UiDialogDrawerFactory
from update_all.ui_model_utilities import Key
from update_all.update_output import NoopUpdateOutput


MAIN_MENU = 'Update All {update_all_version} Settings'
ESC = 27
POWER_OFF = 'power_off'


def selecting(menu, title):
    """The keys that pick this entry of this menu, when it is on its first entry."""
    titles = [entry['title'] for entry in settings_screen_model()['items'][menu]['entries'] if entry]
    return [*[Key.DOWN] * titles.index(title), Key.ENTER]


def downloader_ini_configuring(db_ids):
    return ini_with_db_ids(DB_ID_DISTRIBUTION_MISTER, *db_ids, ALL_DB_IDS['UPDATE_ALL_MISTER'])


class SettingsScreenOpeningTester:
    """Opens the real Settings Screen over an in-memory MiSTer, pressing the given keys on each screen.

    Screens without keys get ENTER, which picks whatever they preselect, and the main menu gets ESC,
    which ends up leaving the Settings Screen. POWER_OFF stops everything on the spot instead.
    """

    def __init__(self, store, advisories=(), news=(), installed_db_ids=(), configured_db_ids=(), keys=None, downloader_return_code=0, store_migrator=None):
        """`store` is what update_all.json holds, or None on a fresh install. With `installed_db_ids` None, Downloader has not listed the installed databases yet.

        The model is the real one with just these `advisories` and `news`, so that what the real model declares on
        the day the tests run opens in front of no test but the ones that ask for it.
        """
        self.initial_downloader_ini = downloader_ini_configuring(configured_db_ids)
        files = {downloader_ini: {'content': self.initial_downloader_ini}}
        if store is not None:
            files[store_json] = {'content': json.dumps(store)}
        self._state = FileSystemState(files=files)
        self.files = self._state.files
        self._write_records = []
        self._file_system = FileSystemFactory(state=self._state, write_records=self._write_records).create_for_system_scope()
        if installed_db_ids is not None:
            self.downloader_lists_installed_databases(installed_db_ids)
        self._os_utils = SpyOsUtils()
        self._os_utils.execute_process_return_code = downloader_return_code
        if downloader_return_code == 0:
            self._os_utils.execute_process_action = self._downloader_uninstalls
        self._keys = keys or {}
        self._advisories = advisories
        self._news = news
        self._store_migrator = store_migrator
        self.painted = []

    def load_main_menu(self, keys=None) -> None:
        self.painted = []
        config_provider = GenericProvider[Config]()
        store_provider = GenericProvider[LocalStore]()
        EnvironmentSetupTester(
            file_system=self._file_system, config_provider=config_provider, store_provider=store_provider,
            local_repository=LocalRepositoryTester(file_system=self._file_system, store_migrator=self._store_migrator),
        ).setup_environment(TerminalSize(columns=80, lines=40), NoopUpdateOutput())
        self._store_writes_before_opening = self._count_store_writes()
        self._drawer_factory = _DrawerFactory(_Drawer(self.painted, self._keys if keys is None else keys))
        settings_screen = SettingsScreenTester(
            config_provider=config_provider,
            store_provider=store_provider,
            file_system=self._file_system,
            os_utils=self._os_utils,
            settings_screen_printer=SettingsScreenPrinterStub(factory=self._drawer_factory),
            ui_runtime=_Runtime(),
            settings_screen_model_factory=self._model,
        )
        try:
            settings_screen.load_main_menu()
        except SystemExit:
            pass

    def _model(self):
        model = settings_screen_model()
        model['items']['advisories'] = _advisories_section(self._advisories)
        model['items']['news'] = _news_section(self._news)
        return model

    def declares_news(self, *news) -> None:
        self._news = news

    def downloader_lists_installed_databases(self, db_ids) -> None:
        self._file_system.write_file_contents(FILE_downloader_fingerprints_json, json.dumps({db_id.lower(): {} for db_id in db_ids}))

    def downloader_ini_configures(self, db_ids) -> None:
        self._file_system.write_file_contents(downloader_ini, downloader_ini_configuring(db_ids))

    def installed(self):
        if not self._file_system.is_file(FILE_downloader_fingerprints_json):
            return None

        return list(json.loads(self._file_system.read_file_contents(FILE_downloader_fingerprints_json)))

    def _downloader_uninstalls(self) -> None:
        _launcher, _env, _quiet, args = self._os_utils.calls_to_execute_process[-1]
        if args[0] != '--uninstall':
            return

        uninstalled = {arg.lower() for arg in args[1:] if not arg.startswith('--')}
        installed = self.installed()
        if installed is not None:
            self.downloader_lists_installed_databases([db_id for db_id in installed if db_id not in uninstalled])
        document = DownloaderIniDocument(self._file_system.read_file_contents(downloader_ini))
        if document.remove_sections(uninstalled):
            self._file_system.write_file_contents(downloader_ini, document.render())

    def screens(self):
        headers = [screen['header'] for screen in self.painted]
        return [header for index, header in enumerate(headers) if index == 0 or headers[index - 1] != header]

    def sections_made(self) -> int:
        return self._drawer_factory.drawers_made

    def write_file(self, path) -> None:
        self._file_system.write_file_contents(path, 'content')

    def has_file(self, path) -> bool:
        return self._file_system.is_file(path)

    def saved_store(self):
        if store_json.lower() not in self.files:
            return None

        return json.loads(self.files[store_json.lower()]['content'])

    def entries_of(self, header):
        return [screen['entries'] for screen in self.painted if screen['header'] == header]

    @staticmethod
    def shown_by(title, entries):
        """What the entry of this title shows next to it, whatever its number in the menu."""
        return next((info for option, info in entries if option.partition(' ')[2] == title), None)

    def store_writes(self) -> int:
        return self._count_store_writes() - self._store_writes_before_opening

    def _count_store_writes(self) -> int:
        return len([record for record in self._write_records if record.scope == 'save_json' and record.data.endswith(store_json.lower())])

    def downloader_commands(self):
        return [args for _launcher, _env, _quiet, args in self._os_utils.calls_to_execute_process]


class _Runtime(UiRuntime):
    def initialize_runtime(self, cb) -> None:
        cb()

    def update(self) -> None:
        pass

    def interrupt(self) -> None:
        pass

    def resume(self) -> None:
        pass


class _DrawerFactory(UiDialogDrawerFactory):
    def __init__(self, drawer):
        self._drawer = drawer
        # The dialog asks for one for every section it makes.
        self.drawers_made = 0

    def create_ui_dialog_drawer(self, interpolator):
        self.drawers_made += 1
        self._drawer.interpolator = interpolator
        return self._drawer


class _Drawer(UiDialogDrawer):
    def __init__(self, painted, keys):
        self._painted = painted
        self._keys = {header: list(header_keys) for header, header_keys in keys.items()}
        self._screen = None
        self.interpolator = None

    def start(self, data):
        self._screen = {'header': data.get('header', ''), 'text': [], 'entries': [], 'actions': []}

    def add_text_line(self, text):
        self._screen['text'].append(text)

    def add_menu_entry(self, option, info, _is_selected=False):
        self._screen['entries'].append((self.interpolator.interpolate(option), self.interpolator.interpolate(info)))

    def add_action(self, action, is_selected=False):
        self._screen['actions'].append((action, is_selected))

    def add_inactive_action(self, _length, _is_selected=False):
        pass

    def show_overscan_preview(self) -> None:
        pass

    def paint(self):
        self._painted.append(self._screen)
        if len(self._painted) > 50:
            raise AssertionError(f'The Settings Screen never closed, it keeps painting: {[screen["header"] for screen in self._painted[-5:]]}')

        header = self._screen['header']
        key = self._keys[header].pop(0) if self._keys.get(header) else ESC if header == MAIN_MENU else Key.ENTER
        if key == POWER_OFF:
            raise SystemExit(0)

        return key

    def clear(self) -> None:
        pass

    def set_key_timeout(self, _timeout_ms: int) -> None:
        pass
