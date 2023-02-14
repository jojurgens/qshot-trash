from pprint import pprint
from qshot.sql.helpers import execute_query


def count_column_use(table, name):
	# SELECT code, projectname, LENGTH(`_metadata`) AS `max_length`, COUNT(id) AS `count`,
	# `_metadata` FROM Shot WHERE `_metadata` <> '' GROUP BY projectname ORDER BY LENGTH(`_metadata`)

	querystr = ("""
SELECT code,
       projectname,
	   LENGTH(`{1}`) as `max_length`,
	   COUNT(id) AS `count`,
	   `{1}`
	   FROM {0}
	   WHERE `{1}` <> ''
	   ORDER BY LENGTH(`{1}`) ASC
	   LIMIT 1000""".format(table, name))
	result = execute_query(querystr.strip())

	if result:
		for res in result:
			print('prj: {projectname}, count: {count}, max: {max_length}'.format(**res))
	else:
		print('None')

if __name__=='__main__':
	count_column_use('Shot', 'movie_date')



"""
TODO:

Up until now, Qshot has used `entity_type` everywhere, but we kind'a
	want to support `type` like in Shotgun. But either way is too much hassle...

	Asset, Assetfile, Config, Media, Note all have `type` columns
	Retired, Activity/Feed, ProcessedEvent, Thumbnail, SchemaColumnDefault have `entity_type`

MIGRATIONS 2023-02-15
----------------------------------

ALTER TABLE qshot4_dev.project CHANGE COLUMN `fm` `fm` INT(11) NULL DEFAULT NULL AFTER `retired`;

ALTER TABLE qshot4_dev.project ADD COLUMN `tb` INT(11) NULL DEFAULT NULL AFTER `fm`;
ALTER TABLE qshot4_dev.project ADD COLUMN `sync_status` VARCHAR(32) NULL DEFAULT NULL COMMENT 'Status of sync withTidsbanken: ignore, synced, new, updated, error' AFTER `tb`;
ALTER TABLE qshot4_dev.project ADD COLUMN `sync_date` DATETIME NULL DEFAULT NULL COMMENT 'Date of last sync with Tidsbanken' AFTER `sync_status`;

ALTER TABLE qshot4_dev.user CHANGE COLUMN `fm` `fm` INT(11) NULL DEFAULT NULL COMMENT 'filemaker' AFTER `created_at`;
ALTER TABLE qshot4_dev.user ADD COLUMN `tb` INT(11) NULL DEFAULT NULL AFTER `fm`;
ALTER TABLE qshot4_dev.user ADD COLUMN `sync_status` VARCHAR(32) NULL DEFAULT NULL COMMENT 'Status of sync with Tidsbanken: ignore, synced, new, updated, error' AFTER `tb`;
ALTER TABLE qshot4_dev.user ADD COLUMN `sync_date` DATETIME NULL DEFAULT NULL COMMENT 'Date of last sync with Tidsbanken' AFTER `sync_status`;

ALTER TABLE qshot4_dev.taskwork ADD COLUMN `tb` INT(11) NULL DEFAULT NULL COMMENT 'Tidsbanken Aktivitet id' AFTER `id`;
ALTER TABLE qshot4_dev.taskwork ADD COLUMN `sync_date` DATETIME NULL DEFAULT NULL COMMENT 'sadadfsadf' AFTER `sync_status`;
ALTER TABLE qshot4_dev.taskwork CHANGE COLUMN `sync_status` `sync_status` VARCHAR(32) NULL DEFAULT '' COMMENT 'ignore, new, updated, synced, error' AFTER `fm`;

ALTER TABLE qshot4_dev.user
	DROP COLUMN `shotgun_status`,
	DROP COLUMN `timetracker_id`,
	DROP COLUMN `bookmarks`,
	DROP COLUMN `intern`,
	DROP COLUMN `superuser`,
	DROP COLUMN `poweruser`,
	DROP COLUMN `__path_thumbnail`,
	DROP COLUMN `__path_thumbnail_source`;

ALTER TABLE qshot4_dev.project
	DROP COLUMN `sg`,
	DROP COLUMN `due`,
	DROP COLUMN `project_id`,
	DROP COLUMN `timetracker_id`,
	DROP COLUMN `timetracker_active`,
	DROP COLUMN `youtube`,
	DROP COLUMN `vimeo`,
	DROP COLUMN `size`,
	DROP COLUMN `file_count`,
	DROP COLUMN `tape`,
	DROP COLUMN `projectunc`,
	CHANGE `year` `year` INT(11) DEFAULT 2023 NULL,
	DROP INDEX `sg`;

ALTER TABLE qshot4_dev.taskwork
    DROP COLUMN `xlink_type`,
	DROP COLUMN `_xtaskwork`,
	DROP COLUMN `_xtaskwork2`;

ALTER TABLE `asset`
	DROP COLUMN `__parents`,
	DROP COLUMN `__path_thumbnail`,
	DROP COLUMN `__path_thumbnail_source`,
	DROP COLUMN `__sub_assets`,
	DROP COLUMN `__path_master`,
	DROP COLUMN `track_shots`;

ALTER TABLE `asset`
	CHANGE COLUMN `type` `type` VARCHAR(64) NULL DEFAULT NULL AFTER `projectname`,
	CHANGE COLUMN `subtype` `subtype` VARCHAR(64) NULL DEFAULT NULL AFTER `type`,
	CHANGE COLUMN `description` `description` TEXT NULL DEFAULT NULL AFTER `technique`;
ALTER TABLE `config`
	CHANGE COLUMN `value` `value` TEXT NULL DEFAULT NULL AFTER `code`;

ALTER TABLE `shot`
	CHANGE COLUMN `sm_vfx` `sm_vfx` VARCHAR(492) NULL DEFAULT NULL AFTER `sm_schedule`,
	CHANGE COLUMN `var_groom` `var_groom` VARCHAR(128) NULL DEFAULT NULL AFTER `slate_count`,
	CHANGE COLUMN `var_look` `var_look` VARCHAR(128) NULL DEFAULT NULL AFTER `var_groom`;

ALTER TABLE `qshot4_dev`.`shot`
    DROP COLUMN `aspect_ratio`,
	DROP COLUMN `movie_duration`,
	DROP COLUMN `movie_date`,
	DROP COLUMN `movie_path`,
	DROP COLUMN `data`,
	DROP COLUMN `fitte`,
	DROP COLUMN `shotgroup_name`,
	DROP COLUMN `old_name`,
	DROP COLUMN `shoot_approved`,
	DROP COLUMN `sched_start`,
	DROP COLUMN `sched_end`,
	DROP COLUMN `comp_week`,
	DROP COLUMN `vfx_denoise`,
	DROP COLUMN `__path_thumbnail`,
	DROP COLUMN `__path_thumbnail_source`,
	DROP COLUMN `sec_per_day_layout`;


ALTER TABLE `candidate`
	DROP COLUMN `sent_mail`;

ALTER TABLE `sequence`
	DROP COLUMN `old_name`,
	DROP COLUMN `path_root`,
	DROP COLUMN `int_ext`,
	DROP COLUMN `screenplay`,
	DROP COLUMN `movie_date`,
	DROP COLUMN `fps`,
	DROP COLUMN `old_code`,
	DROP COLUMN `animatic_2`,
	DROP COLUMN `animatic_3`,
	DROP COLUMN `__path_thumbnail`,
	DROP COLUMN `__path_thumbnail_source`;



##ALTER TABLE `qshot4_dev`.`version`
##	CHANGE `_id_passes` `_id_passes` VARCHAR(1) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	#change `_render_passes` `_render_passes` varchar(1000) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	CHANGE `_errors` `_errors` VARCHAR(512) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	#change `missing_frameranges` `missing_frameranges` varchar(1000) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	CHANGE `comment` `comment` VARCHAR(2048) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	CHANGE `_metadata` `_metadata` VARCHAR(6666) CHARSET latin1 COLLATE latin1_swedish_ci NULL

"""

# navicat
"""
SELECT
	asset.`code`,
	shot.`code`,
	shot.seqname,
	sequence.`code`,
	project.`code`,
	asset.projectname
FROM
	asset
	INNER JOIN
	x_shot_asset
	ON
		asset.id = x_shot_asset.Asset_id
	INNER JOIN
	shot
	ON
		x_shot_asset.Shot_id = shot.id
	INNER JOIN
	sequence
	ON
		shot.sequence_id = sequence.id
	INNER JOIN
	project
	ON
		asset.project_id = project.id AND
		sequence.project_id = project.id AND
		shot.project_id = project.id
WHERE
	sequence.`code` = 'q001.0' AND
	project.`code` = 'solan3'
"""