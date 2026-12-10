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

from typing import Any, Dict, List, Mapping, Optional, Sequence

from update_all.local_repository import LocalRepository
from update_all.local_store import LocalStore
from update_all.logger import Logger
from update_all.other import GenericProvider
from update_all.ui_engine import EffectChain, Interpolator, ProcessKeyResult, UiSection
from update_all.ui_engine_dialog_application import UiDialogDrawer


class AdvisoriesService:
    """Keeps which advisories of the Settings Screen the user closed for good.

    It is written on the spot, without waiting for the Settings Screen to be saved, since an advisory
    must stay closed when the Settings Screen is left without saving.
    """

    def __init__(self, logger: Logger, local_repository: LocalRepository, store_provider: GenericProvider[LocalStore]):
        self._logger = logger
        self._local_repository = local_repository
        self._store_provider = store_provider

    def any_pending_advisory(self, data: Mapping[str, Any]) -> bool:
        """Tells whether there is anything to go through: an advisory that the user did not close, whomever it
        is for, or a closed one that got retired, which going through them forgets."""
        if not self._store_provider.get().get_advisories_enabled():
            return False

        return {entry['id'] for entry in data.get('entries', ())} != set(self._acknowledged())

    def create_section(self, _drawer: UiDialogDrawer, interpolator: Interpolator, data: Dict[str, Any]) -> UiSection:
        return AdvisoriesSection(interpolator, self, data)

    def pending(self, ids: Sequence[str]) -> List[str]:
        """Returns the ones of these advisories, the declared ones, that the user did not close for good. The
        closed ones that are not among them got retired, and get forgotten."""
        acknowledged = self._acknowledged()
        declared = set(ids)
        retired = [advisory_id for advisory_id in acknowledged if advisory_id not in declared]
        if retired:
            self._logger.debug('Advisories forgotten, they got retired: ', retired)
            self._remember([advisory_id for advisory_id in acknowledged if advisory_id in declared])
            self._save()

        closed = set(acknowledged)
        return [advisory_id for advisory_id in ids if advisory_id not in closed]

    def acknowledge(self, advisory_id: str) -> None:
        self._logger.debug('Advisory closed for good: ', advisory_id)
        acknowledged = self._acknowledged()
        if advisory_id not in acknowledged:
            self._remember([*acknowledged, advisory_id])
        self._save()

    def _acknowledged(self) -> List[str]:
        return self._store_provider.get().get_acknowledged_advisories()

    def _remember(self, acknowledged: List[str]) -> None:
        # Always a new list, the one the store holds is never changed in place: the store tells what to save by comparing them.
        self._store_provider.get().set_acknowledged_advisories(acknowledged)

    def _save(self) -> None:
        store = self._store_provider.get()
        if not store.needs_save():
            return

        try:
            self._local_repository.save_store(store)
        except Exception as e:
            self._logger.debug('Could not save which advisories are closed for good.')
            self._logger.debug(e)


# AdvisoriesService, above, knows nothing of what is below, save in `create_section`, which does nothing but make the section.


# A turn that opens no screen would start over at once, without end. This is far more times in a row than anyone starts one over.
_MAX_TURNS_IN_A_ROW = 1000


class AdvisoriesSection(UiSection):
    """The section of the Settings Screen that gives the advisories their turn, before its main menu.

    It paints nothing: every time it is reached it runs the effects of the advisory in turn, whose
    screens open on top of it and come back to it, having told how the turn ended through the turn
    variable. A turn that comes back without having ended starts over.

    The turns go in the order of the entries and only move forward: the advisories passed over, for
    being closed or for their "if" not holding when they got asked, and the ones whose turn ended, wait
    for the next time the Settings Screen is opened. The one whose turn is still open gets asked its
    "if" again every time, and loses its turn once it stops holding.
    """

    def __init__(self, interpolator: Interpolator, advisories_service: AdvisoriesService, data: Mapping[str, Any]):
        self._interpolator = interpolator
        self._service = advisories_service
        self._entries = data.get('entries', ())
        self._ids = [entry['id'] for entry in self._entries]
        # An advisory is always about some users, so one without an "if" is a mistake in the model.
        self._conditions = [entry['if'] for entry in self._entries]
        self._turn_variable: Optional[str] = data['turn_variable'] if self._entries else None
        # The advisory whose turn is open, or else the first one this section did not ask about yet.
        self._position = 0
        self._turn: Optional[int] = None
        self._turns_in_a_row = 0

    def process_key(self) -> Optional[ProcessKeyResult]:
        self._close_turn_if_it_ended()

        index = self._advisory_in_turn()
        if index is None:
            self._turn = None
            return EffectChain([{'type': 'navigate', 'target': 'back'}])

        self._turns_in_a_row = self._turns_in_a_row + 1 if index == self._turn else 1
        if self._turns_in_a_row > _MAX_TURNS_IN_A_ROW:
            raise ValueError(f'Advisory {self._ids[index]} keeps starting its turn over, as a turn that opens no screen does.')

        self._turn = index
        return EffectChain(self._entries[index]['effects'])

    def reset(self) -> None:
        pass

    def clear(self) -> None:
        pass

    def _close_turn_if_it_ended(self) -> None:
        if self._turn is None:
            return

        how = self._interpolator.get_value(self._turn_variable)
        if how == 'done':
            self._service.acknowledge(self._ids[self._turn])
        elif how != 'later':
            return

        self._position = self._turn + 1
        self._turn = None

    def _advisory_in_turn(self) -> Optional[int]:
        pending = set(self._service.pending(self._ids))
        while self._position < len(self._entries):
            if self._ids[self._position] in pending and self._interpolator.check(self._conditions[self._position]) is True:
                return self._position

            self._position += 1

        return None
