SELECT id, `name`, chunks FROM renderjob WHERE `name` LIKE '%comp%' AND `name` NOT LIKE '%nuke%'
/*
ALTER TABLE `qshot4`.`renderjob`
	ADD COLUMN `chunks` INT(11) DEFAULT 0 NULL AFTER `running`;
ALTER TABLE `qshot4`.`renderjob`
	CHANGE `waiting` `waiting` INT(11) DEFAULT 0 NULL AFTER `timecomplete`,
	CHANGE `fucked` `fucked` INT(11) DEFAULT 0 NULL AFTER `waiting`,
	CHANGE `running` `running` INT(11) DEFAULT 0 NULL AFTER `fucked`,
	CHANGE `complete` `complete` INT(16) NULL AFTER `running`,
	CHANGE `chunks` `chunks` INT(11) DEFAULT 0 NULL AFTER `complete`;

ALTER TABLE `qshot4`.`renderjob`
	ADD COLUMN `status_override` VARCHAR(16) NULL AFTER `status`,
	ADD COLUMN `rendertype` VARCHAR(32) NULL AFTER `status_override`,
		CHANGE `deleted` `deleted` TINYINT(1) DEFAULT 0 NULL AFTER `cpu_use`,
	ADD COLUMN `main` TINYINT(1) NULL AFTER `chunks`,
	ADD COLUMN `extra` TINYINT(1) NULL AFTER `main`,
	ADD COLUMN `preview` TINYINT(1) NULL AFTER `extra`,
	ADD COLUMN `still` TINYINT(1) NULL AFTER `preview`,
		CHANGE `dirty` `dirty` TINYINT(4) DEFAULT 0 NULL AFTER `arnold_log`,
	ADD COLUMN `shot_id` INT(11) NULL AFTER `dirty`,
	ADD COLUMN `project_id` INT(11) NULL AFTER `shot_id`,
	ADD COLUMN `software` VARCHAR(16) NULL AFTER `project_id`;

ALTER TABLE `qshot4`.`renderjob` CHANGE `status_override` `status_override` VARCHAR(16) CHARSET latin1 COLLATE latin1_swedish_ci DEFAULT '' NULL,
	CHANGE `peak` `peak` INT(11) DEFAULT 0 NULL, CHANGE `cpu_use` `cpu_use` INT(3) DEFAULT 0 NULL,
	CHANGE `complete` `complete` INT(16) DEFAULT 0 NULL,
	CHANGE `main` `main` TINYINT(1) DEFAULT 0 NULL,
	CHANGE `extra` `extra` TINYINT(1) DEFAULT 0 NULL,
	CHANGE `preview` `preview` TINYINT(1) DEFAULT 0 NULL,
	CHANGE `still` `still` TINYINT(1) DEFAULT 0 NULL,
	CHANGE `software` `software` VARCHAR(16) CHARSET latin1 COLLATE latin1_swedish_ci DEFAULT '' NULL;

UPDATE renderjob SET rendertype='' WHERE rendertype IS NULL;
UPDATE renderjob SET status_override='' WHERE status_override IS NULL;
UPDATE renderjob SET user='' WHERE user IS NULL;
UPDATE renderjob SET software='' WHERE software IS NULL;
*/




UPDATE `renderjob` SET `chunks` = (`complete` + `waiting` +`fucked` + `running`) WHERE chunks = 0;

UPDATE renderjob SET rendertype='render_main', main=1, software='Arnold'
WHERE `name` LIKE 'kutoppen:%main%arnold%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0
	AND chunks>1
	AND `name` NOT LIKE '%preview%';


UPDATE renderjob SET rendertype='render_preview', preview=1, software='Arnold'
WHERE `name` LIKE 'kutoppen:%preview%arnold%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0
	AND chunks>1;


UPDATE renderjob SET rendertype='render_extra', `extra`=1, software='Arnold'
WHERE `name` LIKE 'kutoppen:%arnold%'
	AND `name` NOT LIKE '%main%'
	AND `name` NOT LIKE '%preview%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0
	AND chunks>1;

UPDATE renderjob SET rendertype='render_still', `still`=1, software='Arnold'
WHERE `name` LIKE 'kutoppen:%arnold%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0
	AND chunks=1;

UPDATE renderjob SET rendertype='houdini', software='Houdini'
WHERE `name` LIKE 'kutoppen%houdini%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0;

UPDATE renderjob SET rendertype='comp', software='Nuke'
WHERE `name` LIKE 'kutoppen%(nuke%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0;

UPDATE renderjob SET rendertype='ass', software='Maya'
WHERE `name` LIKE 'kutoppen%(ass%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0;

UPDATE renderjob SET rendertype='cache', software='Maya'
WHERE `name` LIKE '%kutoppen: cache%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0;

UPDATE renderjob SET rendertype='rvio', software='Rvio'
WHERE `name` LIKE '%rvio%'
	AND `name` NOT LIKE '%test%'
	AND deleted=0;

SELECT * FROM renderjob WHERE main+extra+preview+still = 0 AND `name` LIKE 'kutoppen:%arnold%';
