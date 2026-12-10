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
import abc
from typing import Dict, Any, Optional, Union, List, Callable

from update_all.ui_engine import Condition, EffectChain, ProcessKeyResult, UiSection, Interpolator, UiSectionFactory
from update_all.ui_model_utilities import Key


class UiDialogDrawer(abc.ABC):
    def start(self, data):
        """"Start of screen"""

    def add_text_line(self, text):
        """"Adds text line"""

    def add_menu_entry(self, option, info, is_selected=False):
        """"Adds menu entry"""

    def add_action(self, action, is_selected=False):
        """"Adds action"""

    def add_inactive_action(self, length: int, is_selected=False):
        """"Adds action"""

    def show_overscan_preview(self) -> None:
        """Requests an overscan boundary preview when the drawer paints the current screen."""

    def paint(self) -> Union[Key, int]:
        """"Paints all screen UI and returns char"""

    def clear(self) -> None:
        """Clears all the screen"""

    def max_text_lines(self) -> int:
        """Returns max number of text lines that fit on screen. 0 means unlimited."""
        return 0

    def set_key_timeout(self, timeout_ms: int) -> None:
        """Sets read timeout for subsequent paint() calls. -1 means blocking."""

    def set_text_scroll(self, offset: int) -> None:
        """Sets scroll offset for text lines. Applied after wrapping in paint()."""

    def total_text_lines(self) -> int:
        """Returns count of accumulated text lines (after wrapping by add_text_line)."""
        return 0



class UiDialogDrawerFactory(abc.ABC):
    def create_ui_dialog_drawer(self, interpolator: Interpolator) -> UiDialogDrawer:
        """Creates instances of DialogDrawer"""


CustomUiSectionFactory = Callable[[UiDialogDrawer, Interpolator, Dict[str, Any]], UiSection]


class _NavigationState:
    def __init__(self, vertical_limit, horizontal_limit):
        self._position = 0
        self._lateral_position = 0
        self._vertical_limit = vertical_limit
        self._horizontal_limit = horizontal_limit

    def position(self):
        return self._position

    def lateral_position(self):
        return self._lateral_position

    def navigate_up(self):
        self._position -= 1
        if self._position < 0:
            self._position = 0

    def navigate_down(self):
        self._position += 1
        if self._position >= self._vertical_limit:
            self._position = self._vertical_limit - 1

    def navigate_left(self):
        self._lateral_position -= 1
        if self._lateral_position < 0:
            self._lateral_position = 0

    def navigate_right(self):
        self._lateral_position += 1
        if self._lateral_position >= self._horizontal_limit:
            self._lateral_position = self._horizontal_limit - 1

    def reset_lateral_position(self, value=None):
        self._lateral_position = value or 0

    def reset_position(self, value=None):
        self._position = value or 0


class _Message(UiSection):
    def __init__(self, drawer: UiDialogDrawer, data: Dict[str, Any]):
        self._drawer = drawer
        self._data = data
        self._text_scroll = 0
        self._first_render = True

    def process_key(self) -> Optional[ProcessKeyResult]:
        if self._first_render:
            self._first_render = False
            if 'on_idle' in self._data:
                return EffectChain(self._data['on_idle'])

        self._drawer.start(self._data)

        for text_line in self._data['text']:
            self._drawer.add_text_line(text_line)

        self._drawer.set_text_scroll(self._text_scroll)
        self._drawer.add_action(self._data.get('action_name', 'Ok'), is_selected=True)

        key = self._drawer.paint()
        if key == Key.UP:
            self._text_scroll = max(0, self._text_scroll - 1)
        elif key == Key.DOWN:
            total = self._drawer.total_text_lines()
            max_lines = self._drawer.max_text_lines()
            self._text_scroll = _clamp_scroll(self._text_scroll + 1, total, max_lines)
        elif key == Key.ENTER:
            return EffectChain(self._data['effects'])

        return key

    def reset(self) -> None:
        self._first_render = True
        self._text_scroll = 0

    def clear(self) -> None:
        self._drawer.clear()


class _Confirm(UiSection):
    def __init__(self, drawer: UiDialogDrawer, data: Dict[str, Any], state: _NavigationState):
        self._drawer = drawer
        self._data = data
        self._state = state
        self._text_scroll = 0

    def process_key(self) -> Optional[ProcessKeyResult]:
        self._drawer.start(self._data)

        for text_line in self._data['text']:
            self._drawer.add_text_line(text_line)

        self._drawer.set_text_scroll(self._text_scroll)

        for index, action in enumerate(self._data['actions']):
            self._drawer.add_action(action['title'], index == self._state.lateral_position())

        key = self._drawer.paint()
        if key == Key.UP:
            self._text_scroll = max(0, self._text_scroll - 1)
        elif key == Key.DOWN:
            total = self._drawer.total_text_lines()
            max_lines = self._drawer.max_text_lines()
            self._text_scroll = _clamp_scroll(self._text_scroll + 1, total, max_lines)
        elif key == Key.LEFT:
            self._state.navigate_left()
        elif key == Key.RIGHT:
            self._state.navigate_right()
        elif key == Key.ENTER:
            return _make_action_effect_chain(self._data, self._state)

        return key

    def reset(self) -> None:
        self._state.reset_lateral_position()
        if 'preselected_action' not in self._data:
            return

        preselected_action = self._data['preselected_action']
        for index, action in enumerate(self._data['actions']):
            if action['title'] == preselected_action:
                self._state.reset_lateral_position(index)

    def clear(self) -> None:
        self._drawer.clear()


class DialogSectionFactory(UiSectionFactory):
    def __init__(self, dialog_drawer_factory: UiDialogDrawerFactory, custom_ui_factories: Optional[Dict[str, CustomUiSectionFactory]] = None):
        self._dialog_drawer_factory = dialog_drawer_factory
        self._custom_ui_factories = custom_ui_factories or {}

    def create_ui_section(self, ui_type: str, data: Dict[str, Any], interpolator: Interpolator) -> UiSection:
        drawer = self._dialog_drawer_factory.create_ui_dialog_drawer(interpolator)
        if ui_type in self._custom_ui_factories:
            return self._custom_ui_factories[ui_type](drawer, interpolator, data)
        elif ui_type == 'menu':
            state = _NavigationState(self._count_entries(data), len(data.get('actions', {})))
            return _Menu(drawer, data, state, interpolator)
        elif ui_type == 'confirm':
            state = _NavigationState(self._count_entries(data), len(data.get('actions', {})))
            return _Confirm(drawer, data, state)
        elif ui_type == 'message':
            if 'effects' not in data:
                data['effects'] = [{"type": "navigate", "target": "back"}]
            return _Message(drawer, data)
        else:
            raise ValueError(f'Not implemented ui_type: {ui_type}')

    @staticmethod
    def _count_entries(data: Dict[str, Any]) -> int:
        count = 0
        for entry in data.get('entries', []):
            if len(entry) == 0:
                continue
            count += 1
        return count


class _Menu(UiSection):
    def __init__(self, drawer: UiDialogDrawer, data: Dict[str, Any], state: _NavigationState, interpolator: Interpolator):
        self._drawer = drawer
        self._data = data
        self._state = state
        self._interpolator = interpolator
        self._hotkeys = {}
        self._last_hotkey = None
        self._separators = {}
        self._first_render = True
        entries = []
        auto_number = 1
        for entry in self._data['entries']:
            target_index = len(entries)
            if len(entry) == 0:
                self._separators[target_index] = self._separators.get(target_index, 0)
                self._separators[target_index] += 1
                continue

            entry, auto_number = _with_auto_numbered_title(entry, auto_number)
            first_letter = ord(entry['title'][0:1].lower())
            self._hotkeys[first_letter] = self._hotkeys.get(first_letter, [])
            self._hotkeys[first_letter].append(target_index)
            entries.append(entry)

        self._data['entries'] = entries
        self._append_conditional_action_buttons()

    def _append_conditional_action_buttons(self):
        # The layout is derived from the entries: any entry action carrying an "if"
        # condition gets a symbol button appended to the row (its visibility is then
        # ruled by the max-active-actions logic like any other symbol).
        actions = self._data.get('actions', [])
        known_symbols = {action.get('symbol') for action in actions if action.get('type') == 'symbol'}
        for entry in self._data['entries']:
            for symbol, entry_action in entry.get('actions', {}).items():
                if symbol in known_symbols or not isinstance(entry_action, dict) or 'if' not in entry_action:
                    continue

                known_symbols.add(symbol)
                actions.append({'title': symbol.replace('_', ' ').title(), 'type': 'symbol', 'symbol': symbol})

        self._data['actions'] = actions

    def process_key(self) -> Optional[ProcessKeyResult]:
        if self._first_render:
            self._first_render = False
            if 'on_idle' in self._data:
                return EffectChain(self._data['on_idle'])

        self._drawer.start(self._data)

        any_text = False
        for index, text_line in enumerate(self._data.get('text', [])):
            self._drawer.add_text_line(text_line)
            any_text = True

        if any_text:
            self._drawer.add_text_line(' ')

        entry_index = 0
        for index, entry in enumerate(self._data['entries']):
            for _ in range(self._separators.get(index, 0)):
                self._drawer.add_menu_entry('', '', False)

            self._drawer.add_menu_entry(entry['title'], entry.get('description', ''), entry_index == self._state.position())
            entry_index += 1

        actions = self._visible_actions()
        self._ensure_selected_action_selectable(actions)

        current_entry = self._data['entries'][self._state.position()]
        for index, action in enumerate(actions):
            title = action['title']
            is_selected = index == self._state.lateral_position()
            if action['type'] == 'symbol' and not self._is_action_active_for_entry(action['symbol'], current_entry):
                self._drawer.add_inactive_action(len(title), is_selected)
            else:
                self._drawer.add_action(title, is_selected)

        key = self._drawer.paint()
        if key == Key.UP:
            self._last_hotkey = None
            self._state.navigate_up()
            self._clamp_to_active_action(actions)
        elif key == Key.DOWN:
            self._last_hotkey = None
            self._state.navigate_down()
            self._clamp_to_active_action(actions)
        elif key == Key.LEFT:
            self._last_hotkey = None
            self._navigate_active_left(actions)
        elif key == Key.RIGHT:
            self._last_hotkey = None
            self._navigate_active_right(actions)
        elif key == Key.ENTER:
            return _make_action_effect_chain(self._data, self._state, actions)
        elif key in self._hotkeys:
            self._navigate_hotkey(key)
            self._clamp_to_active_action(actions)
        elif key == Key.NONE and 'on_idle' in self._data:
            return EffectChain(self._data['on_idle'])
        elif key != Key.NONE:
            self._last_hotkey = None

        return key

    def _navigate_hotkey(self, key):
        matches = self._hotkeys[key]
        current_position = self._state.position()
        if key == self._last_hotkey and current_position in matches:
            current_match_index = matches.index(current_position)
            self._state.reset_position(matches[(current_match_index + 1) % len(matches)])
        else:
            self._state.reset_position(matches[0])
        self._last_hotkey = key

    def _visible_actions(self):
        # A symbol slot is part of the row only if at least one entry of the menu
        # would render it active; the holes for the other entries are what keeps the
        # row layout stable. Entries where the action is missing or its 'if'
        # does not hold do not count as active.
        return [action for action in self._data['actions'] if self._is_slot_visible(action)]

    def _is_slot_visible(self, action):
        if action['type'] != 'symbol':
            return True

        return any(self._is_action_active_for_entry(action['symbol'], entry) for entry in self._data['entries'])

    def _is_action_active_for_entry(self, symbol, entry):
        entry_action = entry.get('actions', {}).get(symbol)
        if entry_action is None:
            return False

        if isinstance(entry_action, dict):
            # While there is no telling whether its condition holds, it stays out.
            return self._interpolator.check(_conditional_action_condition(entry_action, symbol)) is True

        return True

    def _is_action_active(self, actions, action_index):
        action = actions[action_index]
        if action['type'] != 'symbol':
            return True
        return self._is_action_active_for_entry(action['symbol'], self._data['entries'][self._state.position()])

    def _navigate_active_left(self, actions):
        pos = self._state.lateral_position() - 1
        while pos >= 0 and not self._is_action_active(actions, pos):
            pos -= 1
        if pos >= 0:
            self._state.reset_lateral_position(pos)

    def _navigate_active_right(self, actions):
        pos = self._state.lateral_position() + 1
        num_actions = len(actions)
        while pos < num_actions and not self._is_action_active(actions, pos):
            pos += 1
        if pos < num_actions:
            self._state.reset_lateral_position(pos)

    def _ensure_selected_action_selectable(self, actions):
        # Runs on every render. When we come back to the menu after an action
        # changed what a condition tells (e.g. uninstalling a db makes the "if"
        # of its uninstall action stop holding), the previously selected action
        # can turn into an inactive hole for the current entry, or drop out of
        # the row entirely.
        # Rather than leaving the cursor stranded on the empty slot, snap it to the
        # first selectable action. Normal navigation always keeps the cursor on an
        # active action, so this only fires after such an out-of-band state change.
        pos = self._state.lateral_position()
        if pos < len(actions) and self._is_action_active(actions, pos):
            return
        for index in range(len(actions)):
            if self._is_action_active(actions, index):
                self._state.reset_lateral_position(index)
                return
        self._state.reset_lateral_position(0)

    def _clamp_to_active_action(self, actions):
        # The actions of the row are the ones it was painted with: moving across the entries changes none of them.
        pos = self._state.lateral_position()
        if pos >= len(actions):
            self._state.reset_lateral_position(max(0, len(actions) - 1))
            return
        if self._is_action_active(actions, pos):
            return
        num_actions = len(actions)
        left, right = pos - 1, pos + 1
        while left >= 0 or right < num_actions:
            if left >= 0 and self._is_action_active(actions, left):
                self._state.reset_lateral_position(left)
                return
            if right < num_actions and self._is_action_active(actions, right):
                self._state.reset_lateral_position(right)
                return
            left -= 1
            right += 1

    def reset(self) -> None:
        self._state.reset_lateral_position()

    def clear(self) -> None:
        self._drawer.clear()


def _scroll_text_lines(text_lines: List[str], scroll: int, max_lines: int) -> List[str]:
    if max_lines <= 0 or len(text_lines) <= max_lines:
        return text_lines
    end = min(scroll + max_lines, len(text_lines))
    visible = text_lines[scroll:end]
    if scroll > 0:
        visible[0] = '...'
    if end < len(text_lines):
        visible[-1] = '...'
    return visible


def _clamp_scroll(scroll: int, total: int, max_lines: int) -> int:
    if max_lines <= 0 or total <= max_lines:
        return 0
    return min(scroll, total - max_lines)


def _with_auto_numbered_title(entry: Dict[str, Any], number: int) -> tuple[Dict[str, Any], int]:
    title = entry.get('title', '')
    if not title.startswith('# '):
        return entry, number

    return {**entry, 'title': f'{number}{title[1:]}'}, number + 1


def _make_action_effect_chain(data: Dict[str, Any], state: _NavigationState, actions: Optional[List[Dict[str, Any]]] = None) -> Optional[EffectChain]:
    props = (actions if actions is not None else data['actions'])[state.lateral_position()]
    if props['type'] == 'symbol':
        selection = data['entries'][state.position()]
        if 'actions' not in selection:
            raise ValueError('Selection does not contain nested actions that can be linked to symbol.')

        symbol = props['symbol']
        if symbol not in selection['actions']:
            return None

        chain = selection['actions'][symbol]
        if isinstance(chain, dict):
            chain = _conditional_action_chain(chain, symbol)
        return EffectChain(chain)
    elif props['type'] == 'fixed':
        return EffectChain(props['fixed'])
    else:
        raise Exception(f"Action type '{props['type']}' not valid.")


def _conditional_action_chain(action: Dict[str, Any], symbol: str) -> List[Dict[str, Any]]:
    _conditional_action_condition(action, symbol)
    return action['chain']


def _conditional_action_condition(action: Dict[str, Any], symbol: str) -> Condition:
    # Actions are either plain chains (lists) or conditional actions: a dict with
    # exactly an "if" condition and a "chain" of effects. Anything else is a model bug.
    if not isinstance(action.get('if'), dict) or not isinstance(action.get('chain'), list):
        raise ValueError(f'Conditional action "{symbol}" must be a dict with an "if" condition and a "chain" of effects.')
    return action['if']
