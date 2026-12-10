# Copyright (c) 2022-2026 José Manuel Barroso Galindo <theypsilon@gmail.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
# You can download the latest version of this tool from:
# https://github.com/theypsilon/Update_All_MiSTer
import datetime
import os
import time
import unittest

from test.logger_tester import NoLogger
from update_all.local_store import LocalStore
from update_all.migrations import migration_v7, migration_v8, migration_v9, migration_v10, migration_v11, migration_v12, \
    migration_v13, migration_v14, migration_v15, migration_v16, migration_v17, migrations
from update_all.store_migrator import StoreMigrator, make_new_local_store, news_seen_before, utc_today


class TestMigrations(unittest.TestCase):

    def test_migration_v7___adds_manuals_selector(self):
        local_store = {}

        migration_v7(local_store)

        self.assertEqual(False, local_store['ajgowans_manuals_dbs_general_selector'])

    def test_migration_v8___adds_zaparoo_transition_state(self):
        local_store = {}

        migration_v8(local_store)

        self.assertEqual([], local_store['introduced_related_database_ids'])
        self.assertEqual(False, local_store['zaparoo_frontend_default'])

    def test_migration_v9___with_enabled_zaparoo_frontend_default___creates_zaparoo_frontend_active(self):
        local_store = {'zaparoo_frontend_default': True}

        migration_v9(local_store)

        self.assertEqual(True, local_store['zaparoo_frontend_active'])
        self.assertNotIn('zaparoo_frontend_default', local_store)

    def test_migration_v9___with_disabled_zaparoo_frontend_default___removes_zaparoo_frontend_default_without_creating_active(self):
        local_store = {'zaparoo_frontend_default': False}

        migration_v9(local_store)

        self.assertNotIn('zaparoo_frontend_active', local_store)
        self.assertNotIn('zaparoo_frontend_default', local_store)

    def test_migration_v10___with_zaparoo_frontend_active___removes_zaparoo_frontend_active(self):
        local_store = {'zaparoo_frontend_active': True}

        migration_v10(local_store)

        self.assertNotIn('zaparoo_frontend_active', local_store)
        self.assertNotIn('_dirty', local_store)

    def test_migration_v10___without_zaparoo_frontend_active___does_nothing(self):
        local_store = {}

        migration_v10(local_store)

        self.assertNotIn('zaparoo_frontend_active', local_store)
        self.assertNotIn('_dirty', local_store)

    def test_migration_v11___adds_retroaccount_jt_beta_auto_enable_allowed_without_dirtying_store(self):
        local_store = {}

        migration_v11(local_store)

        self.assertEqual(True, local_store['allow_retroaccount_jt_beta_auto_enable'])
        self.assertNotIn('_dirty', local_store)

    def test_migration_v11___sets_retroaccount_jt_beta_auto_enable_allowed(self):
        local_store = {'allow_retroaccount_jt_beta_auto_enable': False}

        migration_v11(local_store)

        self.assertEqual(True, local_store['allow_retroaccount_jt_beta_auto_enable'])

    def test_migration_v12___adds_artwork_selector(self):
        local_store = {}

        migration_v12(local_store)

        self.assertEqual(False, local_store['chipster6502_artwork_dbs_general_selector'])

    def test_migration_v13___adds_artwork_style_state(self):
        local_store = {}

        migration_v13(local_store)

        self.assertEqual('box2d', local_store['chipster6502_artwork_default_style'])
        self.assertEqual({}, local_store['chipster6502_artwork_db_styles'])

    def test_migration_v14___adds_pinned_linux_transition_flag_and_coin_op_releases_auto_flag(self):
        local_store = {}

        migration_v14(local_store)

        self.assertEqual(False, local_store['introduced_pinned_linux_distribution_mister'])
        self.assertEqual(True, local_store['coin_op_collection_releases_auto'])
        self.assertEqual(True, local_store['jtcores_private_releases_auto'])

    def test_migration_v14___turns_a_disabled_jt_beta_allow_flag_into_auto_off(self):
        local_store = {'allow_retroaccount_jt_beta_auto_enable': False}

        migration_v14(local_store)

        self.assertEqual(False, local_store['jtcores_private_releases_auto'])
        self.assertNotIn('allow_retroaccount_jt_beta_auto_enable', local_store)

    def test_migration_v15___adds_cifs_scripts_transition_flag(self):
        local_store = {}

        migration_v15(local_store)

        self.assertEqual(False, local_store['introduced_cifs_scripts'])

    def test_migration_v16___adds_artwork_screenshots_and_titles_selectors(self):
        local_store = {}

        migration_v16(local_store)

        self.assertEqual(False, local_store['chipster6502_artwork_screenshots_dbs_general_selector'])
        self.assertEqual(False, local_store['chipster6502_artwork_titles_dbs_general_selector'])

    def test_migration_v17___adds_the_advisories_enabled_and_with_none_closed_and_the_news_enabled_and_with_none_seen(self):
        local_store = {}

        migration_v17(local_store)

        self.assertEqual({'advisories': {'ack': [], 'enabled': True}, 'news': {'seen': 0, 'enabled': True}}, local_store)

    def test_make_new_local_store___starts_with_the_advisories_enabled_and_none_closed(self):
        local_store = make_new_local_store(StoreMigrator(migrations(), NoLogger()))

        self.assertEqual({'ack': [], 'enabled': True}, local_store['advisories'])

    def test_store_migrator___on_a_store_from_before_the_advisories___leaves_them_enabled_and_none_closed(self):
        props = {'migration_version': 16}

        StoreMigrator(migrations(), NoLogger()).migrate(props)

        self.assertEqual([], LocalStore(props).get_acknowledged_advisories())
        self.assertIs(True, LocalStore(props).get_advisories_enabled())
        self.assertEqual(len(migrations()), props['migration_version'])

    def test_store_migrator___on_a_store_from_before_the_news___leaves_them_enabled_and_none_seen_so_that_it_gets_every_news(self):
        props = {'migration_version': 16}

        StoreMigrator(migrations(), NoLogger()).migrate(props)

        store = LocalStore(props)
        self.assertEqual((0, True, len(migrations())), (store.get_last_seen_news(), store.get_news_enabled(), props['migration_version']))
        self.assertLess(store.get_last_seen_news(), news_seen_before(datetime.date(2026, 1, 1)) + 1)
        self.assertTrue(store.needs_save())

    def test_store_migrator___on_a_store_that_has_news_already___leaves_them_as_they_were(self):
        props = {'migration_version': 17, 'news': {'seen': 2026121003, 'enabled': False}}

        StoreMigrator(migrations(), NoLogger()).migrate(props)

        self.assertEqual({'seen': 2026121003, 'enabled': False}, props['news'])

    def test_make_new_local_store___starts_with_the_news_enabled_and_seen_up_to_the_ones_from_before_the_day_it_is_made(self):
        day, local_store = _within_a_single_day(lambda: make_new_local_store(StoreMigrator(migrations(), NoLogger())))

        self.assertEqual({'seen': news_seen_before(day), 'enabled': True}, local_store['news'])
        self.assertEqual(len(migrations()), local_store['migration_version'])

    def test_make_new_local_store___takes_the_day_from_the_clock_and_from_no_migration(self):
        day, local_store = _within_a_single_day(lambda: make_new_local_store(StoreMigrator([], NoLogger())))

        self.assertEqual(news_seen_before(day), local_store['news']['seen'])

    def test_news_seen_before___is_the_day_followed_by_00(self):
        for day, expected in (
                (datetime.date(2026, 12, 10), 2026121000),
                (datetime.date(2027, 1, 5), 2027010500),
                (datetime.date(2028, 2, 29), 2028022900),
                (datetime.date(1999, 12, 31), 1999123100),
        ):
            with self.subTest(day=day):
                self.assertEqual(expected, news_seen_before(day))

    def test_news_seen_before___is_below_the_99_news_of_that_day_which_are_below_what_it_is_for_the_next_day(self):
        day = datetime.date(2026, 12, 1)
        for _ in range(1200):
            next_day = day + datetime.timedelta(days=1)

            self.assertLess(news_seen_before(day) + 99, news_seen_before(next_day), day)
            day = next_day

    def test_utc_today___whatever_the_time_zone_of_the_system___is_the_day_in_utc(self):
        if not hasattr(time, 'tzset'):
            self.skipTest('The time zone of the process can not be changed on this system.')

        # At every moment the day in one of the first two is not the day in UTC: they are 26 hours apart.
        for hours_ahead_of_utc, time_zone in ((14, 'XXX-14'), (-12, 'XXX12'), (0, 'UTC0')):
            with self.subTest(time_zone=time_zone):
                self._set_time_zone(time_zone)

                day, (today, days_since_1970) = _within_a_single_day(lambda: (utc_today(), int(time.time() // 86400)))

                self.assertEqual(-hours_ahead_of_utc * 3600, time.timezone)
                self.assertEqual(datetime.date(1970, 1, 1) + datetime.timedelta(days=days_since_1970), today)
                self.assertEqual(day, today)

    def _set_time_zone(self, time_zone):
        before = os.environ.get('TZ')

        def restore():
            if before is None:
                os.environ.pop('TZ', None)
            else:
                os.environ['TZ'] = before
            time.tzset()

        self.addCleanup(restore)
        os.environ['TZ'] = time_zone
        time.tzset()

    def test_store_migrator___after_running_migrations___marks_store_for_persistence(self):
        props = {'migration_version': 0}

        StoreMigrator([lambda _local_store: None], NoLogger()).migrate(props)

        local_store = LocalStore(props)
        self.assertTrue(local_store.needs_save())
        self.assertEqual(1, local_store.unwrap_props()['migration_version'])

    def test_store_migrator___when_already_current___does_not_mark_store_for_persistence(self):
        props = {'migration_version': 1}

        StoreMigrator([lambda _local_store: None], NoLogger()).migrate(props)

        self.assertFalse(LocalStore(props).needs_save())


def _within_a_single_day(scenario):
    while True:
        day = datetime.datetime.now(datetime.timezone.utc).date()
        result = scenario()
        if datetime.datetime.now(datetime.timezone.utc).date() == day:
            return day, result
