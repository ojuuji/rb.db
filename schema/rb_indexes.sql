CREATE UNIQUE INDEX colors_name_idx ON colors(name);

CREATE INDEX themes_parent_id_idx ON themes(parent_id);

CREATE INDEX parts_part_cat_id_idx ON parts(part_cat_id);
CREATE INDEX parts_part_material_idx ON parts(part_material);

CREATE INDEX part_relationships_rel_type_idx ON part_relationships(rel_type);
CREATE INDEX part_relationships_child_part_num_idx ON part_relationships(child_part_num);
CREATE INDEX part_relationships_parent_part_num_idx ON part_relationships(parent_part_num);

CREATE INDEX elements_part_num_color_id_idx ON elements(part_num, color_id);

CREATE INDEX sets_year_idx ON sets(year);
CREATE INDEX sets_theme_id_idx ON sets(theme_id);

CREATE UNIQUE INDEX inventories_set_num_version_idx ON inventories(set_num, version);

CREATE INDEX inventory_minifigs_inventory_id_idx ON inventory_minifigs(inventory_id);
CREATE INDEX inventory_minifigs_fig_num_idx ON inventory_minifigs(fig_num);

CREATE INDEX inventory_parts_inventory_id_idx ON inventory_parts(inventory_id);
CREATE INDEX inventory_parts_part_num_color_id_idx ON inventory_parts(part_num, color_id);

CREATE INDEX inventory_sets_inventory_id_idx ON inventory_sets(inventory_id);
CREATE INDEX inventory_sets_set_num_idx ON inventory_sets(set_num);

CREATE INDEX color_mappings_id_ext_system_idx ON color_mappings(id, ext_system, is_export_id);
CREATE INDEX color_mappings_ext_system_ext_id_idx ON color_mappings(ext_system, ext_id, is_import_id);

CREATE INDEX part_mappings_part_num_ext_system_idx ON part_mappings(part_num, ext_system, is_export_id);
CREATE INDEX part_mappings_ext_system_ext_id_idx ON part_mappings(ext_system, ext_id, is_import_id);

CREATE INDEX set_mappings_set_num_ext_system_idx ON set_mappings(set_num, ext_system);
CREATE INDEX set_mappings_ext_system_ext_id_idx ON set_mappings(ext_system, ext_id);
