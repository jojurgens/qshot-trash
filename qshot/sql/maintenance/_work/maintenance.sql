# VERSION NUMBERS
/*
UPDATE VERSION SET version_number=1  WHeRE version_number = 0 AND CODE LIKE '%v001';
UPDATE VERSION SET version_number=2  WHeRE version_number = 0 AND CODE LIKE '%v002';
UPDATE VERSION SET version_number=3  WHeRE version_number = 0 AND CODE LIKE '%v003';
UPDATE VERSION SET version_number=4  WHeRE version_number = 0 AND CODE LIKE '%v004';
UPDATE VERSION SET version_number=5  WHeRE version_number = 0 AND CODE LIKE '%v005';
UPDATE VERSION SET version_number=6  WHeRE version_number = 0 AND CODE LIKE '%v006';
UPDATE VERSION SET version_number=7  WHeRE version_number = 0 AND CODE LIKE '%v007';
UPDATE VERSION SET version_number=8  WHeRE version_number = 0 AND CODE LIKE '%v008';
UPDATE VERSION SET version_number=9  WHeRE version_number = 0 AND CODE LIKE '%v009';
UPDATE VERSION SET version_number=10 WHeRE version_number = 0 AND CODE LIKE '%v010';
UPDATE VERSION SET version_number=11 WHeRE version_number = 0 AND CODE LIKE '%v011';
UPDATE VERSION SET version_number=12 WHeRE version_number = 0 AND CODE LIKE '%v012';
UPDATE VERSION SET version_number=13 WHeRE version_number = 0 AND CODE LIKE '%v013';
UPDATE VERSION SET version_number=14 WHeRE version_number = 0 AND CODE LIKE '%v014';
UPDATE VERSION SET version_number=15 WHeRE version_number = 0 AND CODE LIKE '%v015';
UPDATE VERSION SET version_number=16 WHeRE version_number = 0 AND CODE LIKE '%v016';
UPDATE VERSION SET version_number=17 WHeRE version_number = 0 AND CODE LIKE '%v017';
UPDATE VERSION SET version_number=18 WHeRE version_number = 0 AND CODE LIKE '%v018';
UPDATE VERSION SET version_number=19 WHeRE version_number = 0 AND CODE LIKE '%v019';
UPDATE VERSION SET version_number=20 WHeRE version_number = 0 AND CODE LIKE '%v020';
UPDATE VERSION SET version_number=21 WHeRE version_number = 0 AND CODE LIKE '%v021';
UPDATE VERSION SET version_number=22 WHeRE version_number = 0 AND CODE LIKE '%v022';
UPDATE VERSION SET version_number=23 WHeRE version_number = 0 AND CODE LIKE '%v023';
UPDATE VERSION SET version_number=24 WHeRE version_number = 0 AND CODE LIKE '%v024';
UPDATE VERSION SET version_number=25 WHeRE version_number = 0 AND CODE LIKE '%v025';
UPDATE VERSION SET version_number=26 WHeRE version_number = 0 AND CODE LIKE '%v026';
UPDATE VERSION SET version_number=27 WHeRE version_number = 0 AND CODE LIKE '%v027';
UPDATE VERSION SET version_number=28 WHeRE version_number = 0 AND CODE LIKE '%v028';
UPDATE VERSION SET version_number=29 WHeRE version_number = 0 AND CODE LIKE '%v029';
UPDATE VERSION SET version_number=30 WHeRE version_number = 0 AND CODE LIKE '%v030';
UPDATE VERSION SET version_number=31 WHeRE version_number = 0 AND CODE LIKE '%v031';
UPDATE VERSION SET version_number=32 WHeRE version_number = 0 AND CODE LIKE '%v032';
UPDATE VERSION SET version_number=33 WHeRE version_number = 0 AND CODE LIKE '%v033';
UPDATE VERSION SET version_number=34 WHeRE version_number = 0 AND CODE LIKE '%v034';
UPDATE VERSION SET version_number=35 WHeRE version_number = 0 AND CODE LIKE '%v035';
UPDATE VERSION SET version_number=36 WHeRE version_number = 0 AND CODE LIKE '%v036';
UPDATE VERSION SET version_number=37 WHeRE version_number = 0 AND CODE LIKE '%v037';
UPDATE VERSION SET version_number=38 WHeRE version_number = 0 AND CODE LIKE '%v038';
UPDATE VERSION SET version_number=39 WHeRE version_number = 0 AND CODE LIKE '%v039';
*/


# EVENT LOG
SELECT new_value FROM eventlog WHERE entity_type='Task' AND attribute_name='comment' LIMIT 10000;
DELETE FROM eventlog WHERE entity_type='Task' AND attribute_name='comment' LIMIT 10000;



SELECT COUNT(*) FROM EventLog WHERE `entity_type`='Version' AND attribute_name='project_id' AND old_value IS NULL;


DELETE FROM EventLog WHERE `entity_type`='Task' AND attribute_name='comment' AND new_value LIKE '%by qdead%'

DELETE FROM EventLog WHERE `entity_type`='Task' 
AND attribute_name IN ('custom_task', 'project_id', 'shot_id', 'projectname', 'step', 'link_type', 'code') 
AND old_value IS NULL


custom_task NONE 0
project_id NONE
shot_id
projectname
step
link_type
CODE

SELECT * FROM EventLog WHERE entity_type='Project' AND entity_id=1476

shot_id sequence_id path_base projectname NAME CODE

/*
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

ALTER TABLE `version`
	CHANGE COLUMN `_render_passes` `_render_passes` TEXT NULL DEFAULT NULL AFTER `_id_passes`,
	CHANGE COLUMN `_errors` `_errors` TEXT NULL DEFAULT NULL AFTER `_render_passes`,
	CHANGE COLUMN `missing_frameranges` `missing_frameranges` TEXT NULL DEFAULT NULL AFTER `_errors`,
	CHANGE COLUMN `comment` `comment` TEXT NULL DEFAULT NULL AFTER `audio_offset`,
	CHANGE COLUMN `_metadata` `_metadata` TEXT NULL DEFAULT NULL AFTER `movie_path`,
	CHANGE COLUMN `_thumbnail` `_thumbnail` TEXT NULL DEFAULT NULL AFTER `tagstr`;

ALTER TABLE `task`
	DROP COLUMN `str1`,
	DROP COLUMN `str2`,
	DROP COLUMN `str3`,
	DROP COLUMN `str4`,
	DROP COLUMN `str5`,
	DROP COLUMN `str6`,
	DROP COLUMN `str7`,
	DROP COLUMN `str8`,
	DROP COLUMN `str9`,
	DROP COLUMN `str10`,
	DROP COLUMN `text1`,
	DROP COLUMN `text2`,
	DROP COLUMN `text3`,
	DROP COLUMN `text4`,
	DROP COLUMN `text5`,
	DROP COLUMN `text6`,
	DROP COLUMN `text7`,
	DROP COLUMN `text8`,
	DROP COLUMN `text9`,
	DROP COLUMN `text10`,
	DROP COLUMN `date1`,
	DROP COLUMN `date2`,
	DROP COLUMN `date3`,
	DROP COLUMN `date4`,
	DROP COLUMN `date5`,
	DROP COLUMN `date6`,
	DROP COLUMN `date7`,
	DROP COLUMN `date8`,
	DROP COLUMN `date9`,
	DROP COLUMN `date10`,
	DROP COLUMN `bid2`,
	DROP COLUMN `bid_adjust2`,
	DROP COLUMN `worked2`,
	DROP COLUMN `remaining2`,
	DROP COLUMN `int1`;
*/
