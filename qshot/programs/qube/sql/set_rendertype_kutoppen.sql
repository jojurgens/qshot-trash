UPDATE `renderjob` SET `chunks` = (`complete` + `waiting` +`fucked` + `running`) WHERE chunks = 0;

UPDATE renderjob SET rendertype='render_main'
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


UPDATE renderjob SET rendertype='comp', software='Nuke'
WHERE (`name` LIKE '%(nuke%' OR `name` LIKE '%_comp%')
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

SELECT * FROM renderjob WHERE rendertype='' AND `name` LIKE 'kutoppen:%arnold%';