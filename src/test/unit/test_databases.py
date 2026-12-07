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

from update_all.config import Config
from update_all.databases import all_dbs, all_mirrors, ids_sequence, ALL_DB_IDS, AllDBs, AllDBsAndiBr, Database, \
    MIRROR_ANDI_BR, MIRROR_MYSTICAL_REALM_ORG, chipster6502_artworkdbs, chipster6502_artwork_box_dbs, \
    chipster6502_artwork_pack_dbs, is_chipster6502_artwork_box_db_id, \
    chipster6502_artwork_style_from_db_url, DEFAULT_ENCC_FORKS, DB_ID_DISTRIBUTION_MISTER, \
    COIN_OP_COLLECTION_RELEASES, DEFAULT_COIN_OP_COLLECTION_RELEASES, coin_op_collection_filter_by_releases, \
    coin_op_collection_releases_by_filter
from update_all.ini_repository import candidate_databases
from update_all.settings_screen_model import settings_screen_model


class TestDatabases(unittest.TestCase):

    def test_candidate_databases_are_as_many_as_different_db_ids_in_all_dbs(self) -> None:
        self.assertEqual(len(ids_sequence()), len(candidate_dbs()))

    def test_candidate_database_ids_are_identical_to_the_different_db_ids_in_all_dbs(self) -> None:
        self.assertSetEqual(set(ids_sequence()), {db.db_id for k, db in candidate_dbs()})

    def test_names_locale_by_db_url___on_wrong_db_url___returns_names_char18_common_jp_locale(self):
        self.assertEqual(names_locale_by_db_url(all_dbs('').NAMES_CHAR18_COMMON_JP_TXT.db_url), names_locale_by_db_url('wrong'))

    def test_names_locale_by_db_url___on_names_char18_common_jp_db_url___returns_proper_region_value(self):
        self.assertEqual('JP', names_locale_by_db_url(all_dbs('').NAMES_CHAR18_COMMON_JP_TXT.db_url)[0])

    def test_distribution_mister_forks___all_share_the_distribution_mister_db_id(self):
        self.assertEqual(
            {DB_ID_DISTRIBUTION_MISTER},
            {db.db_id for db in all_dbs('').distribution_mister_forks().values()},
        )

    def test_distribution_mister_forks___match_the_encc_forks_model_values_in_order_and_default(self):
        encc_forks = settings_screen_model()['variables']['encc_forks']

        self.assertEqual(list(all_dbs('').distribution_mister_forks().keys()), encc_forks['values'])
        self.assertEqual(DEFAULT_ENCC_FORKS, encc_forks['default'])
        self.assertEqual(DEFAULT_ENCC_FORKS, encc_forks['values'][0])
        self.assertEqual(DEFAULT_ENCC_FORKS, Config().encc_forks)

    def test_distribution_mister_forks___every_value_has_a_label_and_a_description_formatter(self):
        formatters = settings_screen_model()['formatters']

        for encc_forks in all_dbs('').distribution_mister_forks():
            self.assertIn(encc_forks, formatters['encc_forks'])
            self.assertIn(encc_forks, formatters['encc_forks_description'])

    def test_db_distribution_mister_by_encc_forks___returns_the_stale_db_by_default_and_for_unknown_values(self):
        dbs = all_dbs('')

        self.assertEqual(dbs.MISTER_PINNED_LINUX_DISTRIBUTION_MISTER, dbs.db_distribution_mister_by_encc_forks(DEFAULT_ENCC_FORKS))
        self.assertEqual(dbs.MISTER_PINNED_LINUX_DISTRIBUTION_MISTER, dbs.db_distribution_mister_by_encc_forks('wrong'))
        self.assertEqual(dbs.MISTER_DEVEL_DISTRIBUTION_MISTER, dbs.db_distribution_mister_by_encc_forks('devel'))

    def test_encc_forks_by_distribution_mister_db_url___round_trips_every_fork_case_insensitively(self):
        dbs = all_dbs('')

        for encc_forks, db in dbs.distribution_mister_forks().items():
            self.assertEqual(encc_forks, dbs.encc_forks_by_distribution_mister_db_url(db.db_url))
            self.assertEqual(encc_forks, dbs.encc_forks_by_distribution_mister_db_url(db.db_url.upper()))

    def test_encc_forks_by_distribution_mister_db_url___on_missing_or_unknown_url___returns_the_default(self):
        dbs = all_dbs('')

        self.assertEqual(DEFAULT_ENCC_FORKS, dbs.encc_forks_by_distribution_mister_db_url(None))
        self.assertEqual(DEFAULT_ENCC_FORKS, dbs.encc_forks_by_distribution_mister_db_url('https://example.com/custom/db.json.zip'))

    def test_encc_forks_by_distribution_mister_db_url___with_andi_br_mirror___recognizes_the_mirrored_urls(self):
        dbs = all_dbs(MIRROR_ANDI_BR)

        for encc_forks, db in dbs.distribution_mister_forks().items():
            self.assertTrue(db.db_url.startswith('https://mister.cc.cd/'))
            self.assertEqual(encc_forks, dbs.encc_forks_by_distribution_mister_db_url(db.db_url))

    def test_coin_op_collection_releases___match_the_model_variable_values_and_defaults(self):
        variable = settings_screen_model()['items']['coin_op_collection_menu']['variables']['coin_op_collection_releases']

        self.assertEqual(list(COIN_OP_COLLECTION_RELEASES), variable['values'])
        self.assertEqual(DEFAULT_COIN_OP_COLLECTION_RELEASES, variable['default'])
        self.assertEqual(DEFAULT_COIN_OP_COLLECTION_RELEASES, Config().coin_op_collection_releases)
        for releases in COIN_OP_COLLECTION_RELEASES:
            self.assertIn(releases, settings_screen_model()['formatters']['coin_op_collection_releases'])

    def test_coin_op_collection_filter_by_releases___public_has_no_filter_beta_excludes_alpha_and_alpha_inherits_mister(self):
        self.assertIsNone(coin_op_collection_filter_by_releases('public'))
        self.assertEqual('[MiSTer] !coinop-collection-alpha', coin_op_collection_filter_by_releases('beta'))
        self.assertEqual('[MiSTer]', coin_op_collection_filter_by_releases('alpha'))
        self.assertIsNone(coin_op_collection_filter_by_releases('wrong'))

    def test_coin_op_collection_releases_by_filter___round_trips_every_release_value(self):
        for releases in COIN_OP_COLLECTION_RELEASES:
            self.assertEqual(releases, coin_op_collection_releases_by_filter(coin_op_collection_filter_by_releases(releases)))

    def test_coin_op_collection_releases_by_filter___on_missing_empty_or_fully_excluding_filter___returns_public(self):
        self.assertEqual('public', coin_op_collection_releases_by_filter(None))
        self.assertEqual('public', coin_op_collection_releases_by_filter('   '))
        self.assertEqual('public', coin_op_collection_releases_by_filter('[MiSTer] !coinop-collection-beta !coinop-collection-alpha'))

    def test_coin_op_collection_releases_by_filter___is_case_insensitive_and_ignores_other_terms(self):
        self.assertEqual('beta', coin_op_collection_releases_by_filter('[mister] arcade !COINOP-COLLECTION-ALPHA'))
        self.assertEqual('alpha', coin_op_collection_releases_by_filter('arcade'))

    def test_all_mirrors___includes_mystical_realm_and_andi_br(self):
        self.assertEqual(
            (MIRROR_MYSTICAL_REALM_ORG, MIRROR_ANDI_BR),
            all_mirrors(),
        )

    def test_shmup_deck___uses_multidatabases_publication(self):
        db = all_dbs('').SHMUP_DECK

        self.assertEqual('MultiDatabases/shmup-deck', db.db_id)
        self.assertEqual('https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/shmup-deck/db.json', db.db_url)
        self.assertEqual('Shmup Deck', db.title)

    def test_cifs_scripts___uses_multidatabases_publication(self):
        db = all_dbs('').CIFS_SCRIPTS

        self.assertEqual('MultiDatabases/cifs-scripts', db.db_id)
        self.assertEqual('https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/cifs-scripts/db.json', db.db_url)
        self.assertEqual('CIFS Scripts', db.title)

    def test_nds4mister___uses_the_db_id_and_url_published_by_its_repository(self):
        db = all_dbs('').NDS4MISTER

        self.assertEqual('nds4mister', db.db_id)
        self.assertEqual(
            'https://raw.githubusercontent.com/SplashDev88/NDS4MiSTer/downloader/db.json',
            db.db_url,
        )
        self.assertEqual('NDS4MiSTer', db.title)

    def test_diablo___uses_multidatabases_publication(self):
        db = all_dbs('').DIABLO

        self.assertEqual('MultiDatabases/diablo', db.db_id)
        self.assertEqual(
            'https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/diablo/db.json.zip',
            db.db_url,
        )
        self.assertEqual('Diablo MiSTer', db.title)

    def test_nblood___uses_multidatabases_publication(self):
        db = all_dbs('').NBLOOD

        self.assertEqual('MultiDatabases/nblood', db.db_id)
        self.assertEqual(
            'https://raw.githubusercontent.com/theypsilon/MultiDatabases_MiSTer/db/nblood/db.json',
            db.db_url,
        )
        self.assertEqual('NBlood MiSTer', db.title)

    def test_all_dbs___with_andi_br_mirror___prepends_proxy_to_every_database_url(self):
        original_dbs = AllDBs()
        mirrored_dbs = all_dbs(MIRROR_ANDI_BR)

        self.assertIsInstance(mirrored_dbs, AllDBsAndiBr)
        for name, original_db in original_dbs.__dict__.items():
            if not isinstance(original_db, Database):
                continue

            with self.subTest(database=name):
                mirrored_db = getattr(mirrored_dbs, name)
                self.assertEqual(original_db.db_id, mirrored_db.db_id)
                self.assertEqual(original_db.title, mirrored_db.title)
                self.assertEqual(
                    'https://mister.cc.cd/' + original_db.db_url,
                    mirrored_db.db_url,
                )

    def test_chipster6502_artwork_box_dbs___contains_every_published_box2d_database_with_derived_url(self):
        artwork_dbs = {db.db_id: db for db in chipster6502_artwork_box_dbs()}

        self.assertEqual(39, len(artwork_dbs))
        self.assertEqual(
            {f'chipster6502/artworkdb-{system}' for system in _ARTWORK_GROUPS_BY_SYSTEM},
            set(artwork_dbs),
        )
        for system, group in _ARTWORK_GROUPS_BY_SYSTEM.items():
            db = artwork_dbs[f'chipster6502/artworkdb-{system}']
            self.assertEqual(
                f'https://raw.githubusercontent.com/chipster6502/artworkdb-{group}/db/{system}_box2d.json.zip',
                db.db_url,
            )
            self.assertTrue(db.title.endswith(' Artwork'))

    def test_chipster6502_artwork_pack_dbs___contain_every_published_screenshots_and_titles_database_with_derived_url(self):
        for pack, style, title_suffix in (('screenshots', 'snap', ' Screenshots'), ('titles', 'title', ' Title Screens')):
            with self.subTest(pack=pack):
                pack_dbs = {db.db_id: db for db in chipster6502_artwork_pack_dbs(pack)}

                self.assertEqual(
                    {f'chipster6502/artworkdb-{system}-{pack}' for system in _ARTWORK_GROUPS_BY_SYSTEM},
                    set(pack_dbs),
                )
                for system, group in _ARTWORK_GROUPS_BY_SYSTEM.items():
                    db = pack_dbs[f'chipster6502/artworkdb-{system}-{pack}']
                    self.assertEqual(
                        f'https://raw.githubusercontent.com/chipster6502/artworkdb-{group}/db/{system}_{style}.json.zip',
                        db.db_url,
                    )
                    self.assertTrue(db.title.endswith(title_suffix))

    def test_chipster6502_artworkdbs___contains_box_art_screenshots_and_titles(self):
        self.assertEqual(
            [
                *[db.db_id for db in chipster6502_artwork_box_dbs()],
                *[db.db_id for db in chipster6502_artwork_pack_dbs('screenshots')],
                *[db.db_id for db in chipster6502_artwork_pack_dbs('titles')],
            ],
            [db.db_id for db in chipster6502_artworkdbs()],
        )

    def test_is_chipster6502_artwork_box_db_id___is_false_for_screenshots_titles_and_other_dbs(self):
        self.assertTrue(is_chipster6502_artwork_box_db_id('chipster6502/artworkdb-nes'))
        self.assertTrue(is_chipster6502_artwork_box_db_id('Chipster6502/ArtworkDB-NES'))
        self.assertFalse(is_chipster6502_artwork_box_db_id('chipster6502/artworkdb-nes-screenshots'))
        self.assertFalse(is_chipster6502_artwork_box_db_id('chipster6502/artworkdb-nes-titles'))
        self.assertFalse(is_chipster6502_artwork_box_db_id('chipster6502/MiSTer_monitor_DB'))

    def test_chipster6502_artwork_pack_dbs___with_unknown_pack___raises(self):
        with self.assertRaises(ValueError):
            chipster6502_artwork_pack_dbs('box2d')

    def test_candidate_databases___uses_each_configured_artwork_style_identifier_in_the_url(self):
        config = Config(artwork_default_style='mixrbv2')
        config.set_artwork_db_style('chipster6502/artworkdb-nes', 'box3d')
        candidates = {db.db_id: db for _variable, db in candidate_databases(config)}

        self.assertEqual(
            'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_box3d.json.zip',
            candidates['chipster6502/artworkdb-nes'].db_url,
        )
        self.assertEqual(
            'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/snes_mixrbv2.json.zip',
            candidates['chipster6502/artworkdb-snes'].db_url,
        )

    def test_candidate_databases___keeps_screenshots_and_titles_urls_regardless_of_artwork_style(self):
        config = Config(artwork_default_style='mixrbv2')
        config.set_artwork_db_style('chipster6502/artworkdb-nes', 'box3d')
        candidates = {db.db_id: db for _variable, db in candidate_databases(config)}

        self.assertEqual(
            'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_snap.json.zip',
            candidates['chipster6502/artworkdb-nes-screenshots'].db_url,
        )
        self.assertEqual(
            'https://raw.githubusercontent.com/chipster6502/artworkdb-nintendo-consoles/db/nes_title.json.zip',
            candidates['chipster6502/artworkdb-nes-titles'].db_url,
        )

    def test_candidate_databases___applies_artwork_style_after_andi_mirror_wrapping(self):
        config = Config(mirror=MIRROR_ANDI_BR)
        config.set_artwork_db_style('chipster6502/artworkdb-nes', 'box3d')
        candidates = {db.db_id: db for _variable, db in candidate_databases(config)}

        self.assertEqual(
            'https://mister.cc.cd/https://raw.githubusercontent.com/chipster6502/'
            'artworkdb-nintendo-consoles/db/nes_box3d.json.zip',
            candidates['chipster6502/artworkdb-nes'].db_url,
        )

    def test_chipster6502_artwork_style_from_db_url___recognizes_identifiers_and_defaults_to_box2d(self):
        base = 'https://example.test/nes_{}.json.zip'

        self.assertEqual('box2d', chipster6502_artwork_style_from_db_url(base.format('box2d')))
        self.assertEqual('box3d', chipster6502_artwork_style_from_db_url(base.format('box3d')))
        self.assertEqual('mixrbv2', chipster6502_artwork_style_from_db_url(base.format('mixrbv2')))
        self.assertEqual('box2d', chipster6502_artwork_style_from_db_url(base.format('unknown')))

def candidate_dbs(): return candidate_databases(Config())
def names_locale_by_db_url(db_url: str) -> tuple[str, str, str]: return all_dbs('').names_locale_by_db_url(db_url)


_ARTWORK_GROUPS_BY_SYSTEM = {
    '3do': 'misc',
    'atari5200': 'atari',
    'atari7800': 'atari',
    'amigacd32': 'misc',
    'arcade': 'arcade',
    'atari2600': 'atari',
    'atarilynx': 'atari',
    'cd-i': 'misc',
    'coleco': 'misc',
    'fds': 'nintendo-consoles',
    'gameboy': 'nintendo-handhelds',
    'gba': 'nintendo-handhelds',
    'gbc': 'nintendo-handhelds',
    'gamegear': 'sega',
    'genesis': 'sega',
    'intellivision': 'misc',
    'jaguar': 'atari',
    'megacd': 'sega',
    'n64': 'nintendo-consoles',
    'neogeo': 'snk',
    'nes': 'nintendo-consoles',
    'neogeo-cd': 'snk',
    'neogeopocket': 'snk',
    'neogeopocket-color': 'snk',
    'odyssey2': 'misc',
    'psx': 'sony',
    's32x': 'sega',
    'sg-1000': 'sega',
    'sms': 'sega',
    'snes': 'nintendo-consoles',
    'satellaview': 'nintendo-consoles',
    'saturn': 'sega',
    'supergrafx': 'nec',
    'tgfx16': 'nec',
    'tgfx16-cd': 'nec',
    'vectrex': 'misc',
    'virtualboy': 'nintendo-consoles',
    'wonderswan': 'misc',
    'wonderswancolor': 'misc',
}
