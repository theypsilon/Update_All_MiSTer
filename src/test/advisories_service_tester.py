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

from test.fake_filesystem import FileSystemFactory
from test.logger_tester import NoLogger
from update_all.advisories import AdvisoriesService
from update_all.file_system import FileSystem
from update_all.local_repository import LocalRepository
from update_all.local_store import LocalStore
from update_all.logger import Logger
from update_all.other import GenericProvider
from update_all.store_migrator import StoreMigrator, make_new_local_store


class AdvisoriesServiceTester(AdvisoriesService):
    def __init__(
            self,
            file_system: FileSystem = None,
            local_repository: LocalRepository = None,
            store_provider: GenericProvider[LocalStore] = None,
            logger: Logger = None,
    ):
        self.file_system = file_system or FileSystemFactory().create_for_system_scope()
        self.logger = logger or NoLogger()
        store_migrator = StoreMigrator([], self.logger)
        self.local_repository = local_repository or LocalRepository(self.logger, self.file_system, store_migrator)
        if store_provider is None:
            store_provider = GenericProvider[LocalStore]()
            store_provider.initialize(LocalStore(make_new_local_store(store_migrator)))
        self.store_provider = store_provider
        super().__init__(
            self.logger,
            self.local_repository,
            self.store_provider,
        )
