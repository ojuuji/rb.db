import pytest

SQL_MINIFIGS_CONTENT = '''
SELECT count(*)
  FROM minifigs m
  JOIN inventories i
    ON m.fig_num = i.set_num
  JOIN %s x
    ON x.inventory_id = i.id
'''

SQL_MAX_THEMES_CHAIN_SIZE = '''
  WITH RECURSIVE rec(id, parent_id, chain_size)
    AS (SELECT id, parent_id, 1
          FROM themes
         UNION
        SELECT t.id, t.parent_id, rec.chain_size + 1
          FROM rec
          JOIN themes t
            ON t.id = rec.parent_id
       )
SELECT max(chain_size)
  FROM rec
'''

SQL_NO_UNIQUE_RELS = '''
SELECT *
  FROM part_relationships
 GROUP BY rel_type, ?
HAVING count(*) = 1
'''

SQL_PART_MATERIALS = '''
SELECT DISTINCT(part_material)
  FROM parts
 ORDER BY 1
'''

SQL_SET_MINIFIG_IMAGES = '''
SELECT img_url
  FROM sets
 WHERE img_url IS NOT NULL
 UNION ALL
SELECT img_url
  FROM minifigs
 WHERE img_url IS NOT NULL
'''

SQL_SET_MINIFIG_IMAGE_URL_FORMAT = rf'''
SELECT img_url
  FROM ({SQL_SET_MINIFIG_IMAGES})
 WHERE img_url NOT REGEXP '^https://cdn\.rebrickable\.com/media/sets/[^/]+/\d+\.jpg$'
'''

SQL_SET_MINIFIG_IMAGE_DUPES = f'''
SELECT img_url
  FROM ({SQL_SET_MINIFIG_IMAGES})
 GROUP BY basename(img_url)
HAVING count(*) > 1
'''


class TestRbTables:
    """Various checks to ensure the docs are still relevant."""

    def test_minifigs_have_standard_parts(self, rbdb):
        assert (0,) != rbdb.execute(SQL_MINIFIGS_CONTENT % 'inventory_parts').fetchone()

    def test_minifigs_do_not_have_minifigs(self, rbdb):
        assert (0,) == rbdb.execute(SQL_MINIFIGS_CONTENT % 'inventory_minifigs').fetchone()

    def test_minifigs_do_not_have_sets(self, rbdb):
        assert (0,) == rbdb.execute(SQL_MINIFIGS_CONTENT % 'inventory_sets').fetchone()

    def test_minifigs_do_not_have_spare_parts(self, rbdb):
        sql = SQL_MINIFIGS_CONTENT % 'inventory_parts' + ' where is_spare'
        assert (0,) == rbdb.execute(sql).fetchone()

    @pytest.mark.parametrize('part_num', ['75c23.75', '134916-740'])
    def test_parts_with_nonstandard_names_still_exist(self, rbdb, part_num):
        rbdb.execute(f"SELECT count(*) FROM parts WHERE part_num = '{part_num}'")
        assert (1,) == rbdb.fetchone()

    def test_max_themes_chain_size(self, rbdb):
        assert (3,) == rbdb.execute(SQL_MAX_THEMES_CHAIN_SIZE).fetchone()

    def test_no_unique_child_rels(self, rbdb):
        assert [] == rbdb.execute(SQL_NO_UNIQUE_RELS, ['child_part_num']).fetchall()

    def test_no_unique_parent_rels(self, rbdb):
        assert [] == rbdb.execute(SQL_NO_UNIQUE_RELS, ['parent_part_num']).fetchall()

    def test_part_materials(self, rbdb):
        materials = [material for material, in rbdb.execute(SQL_PART_MATERIALS)]
        expected = [
            "Cardboard/Paper",
            "Cloth",
            "Flexible Plastic",
            "Foam",
            "Metal",
            "Plastic",
            "Rubber",
        ]
        assert materials == expected

    def test_sets_and_minifigs_image_url_format(self, rbdb):
        assert [] == rbdb.execute(SQL_SET_MINIFIG_IMAGE_URL_FORMAT).fetchall()

    def test_sets_and_minifigs_share_image_id_pool(self, rbdb):
        assert [] == rbdb.execute(SQL_SET_MINIFIG_IMAGE_DUPES).fetchall()
