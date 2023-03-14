from pprint import pprint
from qshot.sql.helpers import execute_query
from qshot.sql.helpers import _sq_exe as exquery

tables = exquery('SHOW TABLES from qshot4')

print('table\tcol\tcount\tlatest\max')

for table in tables:
	table = table['Tables_in_qshot4']
	if not table.startswith('_') \
	   and table not in ('asset_copy1','baserole','benchmark','nc_evolutions', 'activity', 'eventlog'):

		columns = exquery('SHOW COLUMNS FROM %s' % table)
		columnnames = [col['Field'] for col in columns]
		for col in columns:
			if col['Type'].startswith('varchar'):
				retard = ' AND retired=0' if 'retired' in columns else ''

				count = exquery(
					'SELECT count(*) AS cunt FROM `{table}`'
					' WHERE `{col}` <> "" {retired}'
					.format(
						table = table,
						col = col['Field'],
						retired = ' AND retired=0' if 'retired' in columnnames else '')
					)[0]['cunt']

				if count > 1000:
					continue

				if count:
					maxlen = exquery(
						'SELECT MAX(CHAR_LENGTH(`{col}`)) AS max_length FROM `{table}`'
						'{retired}'
						.format(col = col['Field'],
								table = table,
								retired = 'WHERE retired=0' if 'retired' in columnnames else '')
						)[0]['max_length']

					if 'updated_at' in columns:
						latest = exquery(
							"SELECT updated_at FROM `{table}`"
							" WHERE `{col}` <> ''{retired}"
							" GROUP BY updated_at"
							" ORDER BY updated_at DESC"
							" LIMIT 1"
							.format(table = table,
									col = col['Field'],
									retired = ' AND retired=0' if 'retired' in columnnames else ''
									)
							)[0]['updated_at']
					else:
						latest = ''
				else:
					maxlen = 0
					latest = ''

				print('{table}\t{colname}\t{count}\t{latest}\t{maxlen} '
					  .format(colname=col['Field'], **locals()))


col
"""
table	col	count	latest	max
Shot
	path_root	500	2022-01-27 14:46:19	71
	comments	880	2019-03-09 15:33:19	281
	published	112	2017-10-11 15:32:32	19
	screenplay	416	2019-03-09 15:38:48	8794
	int_ext	326	2019-03-09 15:38:48	8
	movie_duration	0	-	0
	movie_path	0	-	0
	data	0	-	0
	shotgroup_name	1	2020-10-22 13:00:05	23
	sm_passes	844	2023-01-18 12:20:36	398
	sm_cheese	343	2020-10-22 13:00:33	18
	sm_prop_special	197	2018-05-09 20:25:46	25
	sm_schedule	17	2020-10-22 12:59:23	6
	sm_anm_cuts	888	2017-10-11 15:32:32	19
	splitscreen	53	2020-10-22 13:00:01	10
	lut	317	2020-10-22 13:00:27	8
	_metadata	15	2020-10-22 13:00:23	25
	sm_custom_light	5	2018-06-19 18:26:03	19
	_cache_parent_child	88	2022-05-29 18:16:09	187
	sm_shoot_comment	0	-	0
	sm_framing	75	2023-02-04 11:02:07	3
	var_groom	476	2023-02-13 20:06:38	39
	var_look	246	2023-02-13 20:06:38	45
"""



##
##"""
##
##ALTER TABLE `version`
##	CHANGE COLUMN `_render_passes` `_render_passes` TEXT NULL DEFAULT NULL AFTER `_id_passes`,
##	CHANGE COLUMN `_errors` `_errors` TEXT NULL DEFAULT NULL AFTER `_render_passes`,
##	CHANGE COLUMN `missing_frameranges` `missing_frameranges` TEXT NULL DEFAULT NULL AFTER `_errors`,
##	CHANGE COLUMN `comment` `comment` TEXT NULL DEFAULT NULL AFTER `audio_offset`,
##	CHANGE COLUMN `_metadata` `_metadata` TEXT NULL DEFAULT NULL AFTER `movie_path`,
##	CHANGE COLUMN `_thumbnail` `_thumbnail` TEXT NULL DEFAULT NULL AFTER `tagstr`;
##"""
####from qshot.sql.model import Version
####vvv = Version.find(Version.comment!=None)
##
##def count_column_use(table, name):
##	# SELECT code, projectname, LENGTH(`_metadata`) AS `max_length`, COUNT(id) AS `count`,
##	# `_metadata` FROM Shot WHERE `_metadata` <> '' GROUP BY projectname ORDER BY LENGTH(`_metadata`)
##
##	querystr = ("""
##SELECT code,
##       projectname,
##	   LENGTH(`{1}`) as `max_length`,
##	   COUNT(id) AS `count`,
##	   `{1}`
##	   FROM {0}
##	   WHERE `{1}` <> ''
##	   ORDER BY LENGTH(`{1}`) ASC
##	   LIMIT 1000""".format(table, name))
##	result = execute_query(querystr.strip())
##
##	if result:
##		for res in result:
##			print('prj: {projectname}, count: {count}, max: {max_length}'.format(**res))
##	else:
##		print('None')
##
##if __name__=='__main__':
##	count_column_use('Shot', 'movie_date')
##
##
##
##"""
##
##ALTER TABLE qshot4_dev.user
##	DROP COLUMN `shotgun_status`,
##	DROP COLUMN `timetracker_id`,
##	DROP COLUMN `bookmarks`,
##	DROP COLUMN `intern`,
##	DROP COLUMN `superuser`,
##	DROP COLUMN `poweruser`,
##	DROP COLUMN `__path_thumbnail`,
##	DROP COLUMN `__path_thumbnail_source`;
##
##ALTER TABLE qshot4_dev.project
##	DROP COLUMN `sg`,
##	DROP COLUMN `due`,
##	DROP COLUMN `project_id`,
##	DROP COLUMN `timetracker_id`,
##	DROP COLUMN `timetracker_active`,
##	DROP COLUMN `youtube`,
##	DROP COLUMN `vimeo`,
##	DROP COLUMN `size`,
##	DROP COLUMN `file_count`,
##	DROP COLUMN `tape`,
##	DROP COLUMN `projectunc`,
##	CHANGE `year` `year` INT(11) DEFAULT 2023 NULL,
##	DROP INDEX `sg`;
##
##ALTER TABLE qshot4_dev.taskwork
##    DROP COLUMN `xlink_type`,
##	DROP COLUMN `_xtaskwork`,
##	DROP COLUMN `_xtaskwork2`;
##
##ALTER TABLE `asset`
##	DROP COLUMN `__parents`,
##	DROP COLUMN `__path_thumbnail`,
##	DROP COLUMN `__path_thumbnail_source`,
##	DROP COLUMN `__sub_assets`,
##	DROP COLUMN `__path_master`,
##	DROP COLUMN `track_shots`;
##
##ALTER TABLE `asset`
##	CHANGE COLUMN `type` `type` VARCHAR(64) NULL DEFAULT NULL AFTER `projectname`,
##	CHANGE COLUMN `subtype` `subtype` VARCHAR(64) NULL DEFAULT NULL AFTER `type`,
##	CHANGE COLUMN `description` `description` TEXT NULL DEFAULT NULL AFTER `technique`;
##ALTER TABLE `config`
##	CHANGE COLUMN `value` `value` TEXT NULL DEFAULT NULL AFTER `code`;
##
##ALTER TABLE `shot`
##	CHANGE COLUMN `sm_vfx` `sm_vfx` VARCHAR(492) NULL DEFAULT NULL AFTER `sm_schedule`,
##	CHANGE COLUMN `var_groom` `var_groom` VARCHAR(128) NULL DEFAULT NULL AFTER `slate_count`,
##	CHANGE COLUMN `var_look` `var_look` VARCHAR(128) NULL DEFAULT NULL AFTER `var_groom`;
##
##ALTER TABLE `qshot4_dev`.`shot`
##    DROP COLUMN `aspect_ratio`,
##	DROP COLUMN `movie_duration`,
##	DROP COLUMN `movie_date`,
##	DROP COLUMN `movie_path`,
##	DROP COLUMN `data`,
##	DROP COLUMN `fitte`,
##	DROP COLUMN `shotgroup_name`,
##	DROP COLUMN `old_name`,
##	DROP COLUMN `shoot_approved`,
##	DROP COLUMN `sched_start`,
##	DROP COLUMN `sched_end`,
##	DROP COLUMN `comp_week`,
##	DROP COLUMN `vfx_denoise`,
##	DROP COLUMN `__path_thumbnail`,
##	DROP COLUMN `__path_thumbnail_source`,
##	DROP COLUMN `sec_per_day_layout`;
##
##
##ALTER TABLE `candidate`
##	DROP COLUMN `sent_mail`;
##
##ALTER TABLE `sequence`
##	DROP COLUMN `old_name`,
##	DROP COLUMN `path_root`,
##	DROP COLUMN `int_ext`,
##	DROP COLUMN `screenplay`,
##	DROP COLUMN `movie_date`,
##	DROP COLUMN `fps`,
##	DROP COLUMN `old_code`,
##	DROP COLUMN `animatic_2`,
##	DROP COLUMN `animatic_3`,
##	DROP COLUMN `__path_thumbnail`,
##	DROP COLUMN `__path_thumbnail_source`;
##
##
##
##ALTER TABLE `qshot4_dev`.`version`
##	CHANGE `_id_passes` `_id_passes` VARCHAR(1) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	#change `_render_passes` `_render_passes` varchar(1000) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	CHANGE `_errors` `_errors` VARCHAR(512) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	#change `missing_frameranges` `missing_frameranges` varchar(1000) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	CHANGE `comment` `comment` VARCHAR(2048) CHARSET latin1 COLLATE latin1_swedish_ci NULL,
##	CHANGE `_metadata` `_metadata` VARCHAR(6666) CHARSET latin1 COLLATE latin1_swedish_ci NULL
##
##"""
##
### navicat
##"""
##SELECT
##	asset.`code`,
##	shot.`code`,
##	shot.seqname,
##	sequence.`code`,
##	project.`code`,
##	asset.projectname
##FROM
##	asset
##	INNER JOIN
##	x_shot_asset
##	ON
##		asset.id = x_shot_asset.Asset_id
##	INNER JOIN
##	shot
##	ON
##		x_shot_asset.Shot_id = shot.id
##	INNER JOIN
##	sequence
##	ON
##		shot.sequence_id = sequence.id
##	INNER JOIN
##	project
##	ON
##		asset.project_id = project.id AND
##		sequence.project_id = project.id AND
##		shot.project_id = project.id
##WHERE
##	sequence.`code` = 'q001.0' AND
##	project.`code` = 'solan3'
##"""