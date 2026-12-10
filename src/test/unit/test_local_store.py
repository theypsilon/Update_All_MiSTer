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
import unittest

from update_all.local_store import LocalStore


class TestLocalStore(unittest.TestCase):

    def test_generic_set___when_field_is_missing___adds_field_and_marks_store_dirty(self):
        store = LocalStore({})

        store.generic_set('some_field', False)

        self.assertEqual(False, store.unwrap_props()['some_field'])
        self.assertEqual(['some_field'], store.changed_fields())

    def test_set_download_beta_cores___updates_field_and_marks_store_dirty(self):
        store = LocalStore({'download_beta_cores': True})

        store.set_download_beta_cores(False)

        self.assertEqual(False, store.get_download_beta_cores())
        self.assertEqual(['download_beta_cores'], store.changed_fields())

    def test_set_jtcores_private_releases_auto___updates_field_and_marks_store_dirty(self):
        store = LocalStore({'jtcores_private_releases_auto': True})

        store.set_jtcores_private_releases_auto(False)

        self.assertEqual(False, store.get_jtcores_private_releases_auto())
        self.assertEqual(['jtcores_private_releases_auto'], store.changed_fields())

    def test_set_introduced_cifs_scripts___adds_field_and_marks_store_dirty(self):
        store = LocalStore({})

        store.set_introduced_cifs_scripts(True)

        self.assertEqual(True, store.get_introduced_cifs_scripts())
        self.assertEqual(['introduced_cifs_scripts'], store.changed_fields())

    def test_set_chipster6502_artwork_screenshots_dbs_general_selector___adds_field_and_marks_store_dirty(self):
        store = LocalStore({})

        store.set_chipster6502_artwork_screenshots_dbs_general_selector(True)

        self.assertEqual(True, store.get_chipster6502_artwork_screenshots_dbs_general_selector())
        self.assertEqual(['chipster6502_artwork_screenshots_dbs_general_selector'], store.changed_fields())

    def test_set_chipster6502_artwork_titles_dbs_general_selector___adds_field_and_marks_store_dirty(self):
        store = LocalStore({})

        store.set_chipster6502_artwork_titles_dbs_general_selector(True)

        self.assertEqual(True, store.get_chipster6502_artwork_titles_dbs_general_selector())
        self.assertEqual(['chipster6502_artwork_titles_dbs_general_selector'], store.changed_fields())

    def test_set_introduced_pinned_linux_distribution_mister___adds_field_and_marks_store_dirty(self):
        store = LocalStore({})

        store.set_introduced_pinned_linux_distribution_mister(True)

        self.assertEqual(True, store.get_introduced_pinned_linux_distribution_mister())
        self.assertEqual(['introduced_pinned_linux_distribution_mister'], store.changed_fields())

    def test_set_acknowledged_advisories___with_other_ids___holds_them_and_marks_the_advisories_dirty(self):
        store = LocalStore({'advisories': {'ack': ['some_advisory'], 'enabled': True}})

        store.set_acknowledged_advisories(['some_advisory', 'another_advisory'])

        self.assertEqual(['some_advisory', 'another_advisory'], store.get_acknowledged_advisories())
        self.assertEqual(['advisories'], store.changed_fields())

    def test_set_acknowledged_advisories___with_the_ids_it_holds___leaves_the_store_clean(self):
        store = LocalStore({'advisories': {'ack': ['some_advisory'], 'enabled': True}})

        store.set_acknowledged_advisories(['some_advisory'])

        self.assertFalse(store.needs_save())

    def test_set_acknowledged_advisories___whether_the_advisories_are_enabled_or_not___leaves_that_as_it_was(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = LocalStore({'advisories': {'ack': [], 'enabled': enabled}})

                store.set_acknowledged_advisories(['some_advisory'])

                self.assertEqual(enabled, store.get_advisories_enabled())
                self.assertEqual({'ack': ['some_advisory'], 'enabled': enabled}, store.unwrap_props()['advisories'])

    def test_set_advisories_enabled___with_the_other_value___holds_it_and_marks_the_advisories_dirty(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = LocalStore({'advisories': {'ack': [], 'enabled': not enabled}})

                store.set_advisories_enabled(enabled)

                self.assertEqual(enabled, store.get_advisories_enabled())
                self.assertEqual(['advisories'], store.changed_fields())

    def test_set_advisories_enabled___with_the_value_it_holds___leaves_the_store_clean(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = LocalStore({'advisories': {'ack': [], 'enabled': enabled}})

                store.set_advisories_enabled(enabled)

                self.assertFalse(store.needs_save())

    def test_set_advisories_enabled___with_acknowledged_advisories___leaves_them_as_they_were(self):
        store = LocalStore({'advisories': {'ack': ['some_advisory', 'another_advisory'], 'enabled': True}})

        store.set_advisories_enabled(False)

        self.assertEqual(['some_advisory', 'another_advisory'], store.get_acknowledged_advisories())
        self.assertEqual({'ack': ['some_advisory', 'another_advisory'], 'enabled': False}, store.unwrap_props()['advisories'])

    def test_clone___after_changing_what_the_clone_holds_about_the_advisories___leaves_the_original_as_it_was(self):
        store = LocalStore({'advisories': {'ack': ['some_advisory'], 'enabled': True}})

        clone = store.clone()
        clone.set_advisories_enabled(False)
        clone.set_acknowledged_advisories([])

        self.assertEqual({'ack': ['some_advisory'], 'enabled': True}, store.unwrap_props()['advisories'])
        self.assertFalse(store.needs_save())

    def test_set_last_seen_news___with_another_news___holds_it_and_marks_the_news_dirty(self):
        store = LocalStore({'news': {'seen': 2026121000, 'enabled': True}})

        store.set_last_seen_news(2026121502)

        self.assertEqual(2026121502, store.get_last_seen_news())
        self.assertEqual(['news'], store.changed_fields())

    def test_set_last_seen_news___with_the_news_it_holds___leaves_the_store_clean(self):
        store = LocalStore({'news': {'seen': 2026121502, 'enabled': True}})

        store.set_last_seen_news(2026121502)

        self.assertFalse(store.needs_save())

    def test_set_last_seen_news___whether_the_news_are_enabled_or_not___leaves_that_as_it_was(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = LocalStore({'news': {'seen': 0, 'enabled': enabled}})

                store.set_last_seen_news(2026121001)

                self.assertEqual(enabled, store.get_news_enabled())
                self.assertEqual({'seen': 2026121001, 'enabled': enabled}, store.unwrap_props()['news'])

    def test_set_news_enabled___with_the_other_value___holds_it_and_marks_the_news_dirty(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = LocalStore({'news': {'seen': 0, 'enabled': not enabled}})

                store.set_news_enabled(enabled)

                self.assertEqual(enabled, store.get_news_enabled())
                self.assertEqual(['news'], store.changed_fields())

    def test_set_news_enabled___with_the_value_it_holds___leaves_the_store_clean(self):
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                store = LocalStore({'news': {'seen': 0, 'enabled': enabled}})

                store.set_news_enabled(enabled)

                self.assertFalse(store.needs_save())

    def test_set_news_enabled___with_a_news_seen___leaves_it_as_it_was(self):
        store = LocalStore({'news': {'seen': 2026121502, 'enabled': True}})

        store.set_news_enabled(False)

        self.assertEqual(2026121502, store.get_last_seen_news())
        self.assertEqual({'seen': 2026121502, 'enabled': False}, store.unwrap_props()['news'])

    def test_clone___after_changing_what_the_clone_holds_about_the_news___leaves_the_original_as_it_was(self):
        store = LocalStore({'news': {'seen': 2026121000, 'enabled': True}})

        clone = store.clone()
        clone.set_news_enabled(False)
        clone.set_last_seen_news(2026121502)

        self.assertEqual({'seen': 2026121000, 'enabled': True}, store.unwrap_props()['news'])
        self.assertFalse(store.needs_save())

    def test_setters_of_the_news___leave_what_the_store_holds_about_the_advisories_as_it_was_and_the_other_way_around(self):
        store = LocalStore({'advisories': {'ack': ['some_advisory'], 'enabled': True}, 'news': {'seen': 2026121000, 'enabled': True}})

        store.set_last_seen_news(2026121502)
        store.set_news_enabled(False)
        after_the_news = store.changed_fields(), dict(store.unwrap_props()['advisories'])
        store.mark_as_cleaned()
        store.set_acknowledged_advisories(['some_advisory', 'another_advisory'])
        store.set_advisories_enabled(False)

        self.assertEqual((['news'], {'ack': ['some_advisory'], 'enabled': True}), after_the_news)
        self.assertEqual(['advisories'], store.changed_fields())
        self.assertEqual({'seen': 2026121502, 'enabled': False}, store.unwrap_props()['news'])
