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

from typing import Any, Dict, Iterable, List, Mapping, Optional

from update_all.local_repository import LocalRepository
from update_all.local_store import LocalStore
from update_all.logger import Logger
from update_all.other import GenericProvider
from update_all.ui_engine import EffectChain, Interpolator, ProcessKeyResult, UiSection
from update_all.ui_engine_dialog_application import UiDialogDrawer


class NewsService:
    """Keeps up to which news of the Settings Screen the user has seen: their ids sort by date, so the
    store holds just the last one seen, `seen` in its `news`.

    It is written on the spot, without waiting for the Settings Screen to be saved, since a news must
    stay seen when the Settings Screen is left without saving.
    """

    def __init__(self, logger: Logger, local_repository: LocalRepository, store_provider: GenericProvider[LocalStore]):
        self._logger = logger
        self._local_repository = local_repository
        self._store_provider = store_provider

    def any_unseen_news(self, data: Mapping[str, Any]) -> bool:
        store = self._store_provider.get()
        if not store.get_news_enabled():
            return False

        seen = store.get_last_seen_news()
        return any(entry['id'] > seen for entry in data.get('entries', ()))

    def create_section(self, _drawer: UiDialogDrawer, _interpolator: Interpolator, data: Dict[str, Any]) -> UiSection:
        return NewsSection(self, data)

    def unseen(self, ids: Iterable[int]) -> List[int]:
        seen = self._store_provider.get().get_last_seen_news()
        return sorted(news_id for news_id in ids if news_id > seen)

    def mark_seen(self, news_id: int) -> None:
        store = self._store_provider.get()
        if news_id > store.get_last_seen_news():
            self._logger.debug('News seen: ', news_id)
            store.set_last_seen_news(news_id)

        if not store.needs_save():
            return

        try:
            self._local_repository.save_store(store)
        except Exception as e:
            self._logger.debug('Could not save which news the user has seen.')
            self._logger.debug(e)


# NewsService, above, knows nothing of what is below, save in `create_section`, which does nothing but make the section.


class NewsSection(UiSection):
    """The section of the Settings Screen that shows the news the user did not see yet, before its main menu.

    It paints nothing: every time it is reached it runs the effects of the oldest news the user did not
    see, whose screens open on top of it and come back to it. Coming back is what makes a news seen,
    whatever its screens did meanwhile.
    """

    def __init__(self, news_service: NewsService, data: Mapping[str, Any]):
        self._service = news_service
        self._effects = {entry['id']: entry['effects'] for entry in data.get('entries', ())}
        self._showing: Optional[int] = None

    def process_key(self) -> Optional[ProcessKeyResult]:
        if self._showing is not None:
            self._service.mark_seen(self._showing)
            self._showing = None

        unseen = self._service.unseen(self._effects)
        if len(unseen) == 0:
            return EffectChain([{'type': 'navigate', 'target': 'back'}])

        self._showing = unseen[0]
        return EffectChain(self._effects[self._showing])

    def reset(self) -> None:
        pass

    def clear(self) -> None:
        pass
