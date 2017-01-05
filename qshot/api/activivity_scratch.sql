
/*
SELECT count(id), projectname FROM activity WHERE `group`='task_status' group by projectname
DELETE FROM activity WHERE `group`='task_status';
*/
UPDATE Activity SET `group` = 'version_purge'   WHERE `group` IS NULL AND  (CODE LIKE '%purged_version%' OR CODE LIKE '%version_already_purged%') AND `group` != 'version_purge';
UPDATE Activity SET `group` = 'xsheet_create'   WHERE `group` IS NULL AND  CODE LIKE '%Created Xsheet%'   AND `group` != 'xsheet_create';
UPDATE Activity SET `group` = 'audio_create'    WHERE `group` IS NULL AND  CODE LIKE '%Exported audio%'   AND `group` != 'audio_create';
UPDATE Activity SET `group` = 'version_move'    WHERE `group` IS NULL AND  CODE LIKE '%moved_version%'    AND `group` != 'version_move'; /* nah */
UPDATE Activity SET `group` = 'shot_create'     WHERE `group` IS NULL AND  CODE LIKE '%Created Shot%'     AND `group` != 'shot_create';
UPDATE Activity SET `group` = 'version_created' WHERE `group` IS NULL AND  CODE LIKE '%Created version%'  AND `group` != 'version_created';
UPDATE Activity SET `group` = 'take_create'     WHERE `group` IS NULL AND  CODE LIKE '%Created Take%'     AND `group` != 'take_create';
UPDATE Activity SET `group` = 'schedule_week'                WHERE `group` IS NULL AND  CODE LIKE '%schedule_week%'         AND `group` != 'schedule_week';
UPDATE Activity SET `group` = 'sequence_tasks_update'        WHERE `group` IS NULL AND  CODE LIKE 'update_sequence_tasks%'  AND `group` != 'sequence_tasks_update';
UPDATE Activity SET `group` = 'editorial_change_shot_length' WHERE `group` IS NULL AND  CODE LIKE 'Changed length%'         AND `group` != 'editorial_change_shot_length';



SELECT COUNT(`group`), `group` FROM activity GROUP BY `group` ORDER BY COUNT(`group`) DESC

DELETE FROM activity WHERE `group`='task_status';
DELETE FROM activity WHERE `group`='take_shoot';
DELETE FROM activity WHERE `group`='shot_created' or name = 'created shot';
DELETE FROM activity WHERE `group`='version_created';
DELETE FROM activity WHERE `group`='shot_renamed';
DELETE FROM activity WHERE `group`='shot_length_changed';


/*task querues

# and attribute_name not in ('project_id', 'asset_id', 'code', 'retired','notes','sequence_id',
#			   'bid_days','worked','remaining','projectname','link_type','step',
#			   'shot_id','status_changed','progress')*/
*/
SELECT EventLog.id,EventLog.created_at,EventLog.user, EventLog.old_value,EventLog.new_value,
Task.id AS 'Task.id', Task.code AS 'Task.code', Task.shot_id AS 'Task.shot_id'
FROM EventLog,Task
WHERE EventLog.entity_type = 'Task'
  AND EventLog.projectname='Hakkebakke'
  AND EventLog.attribute_name ='status'
  AND EventLog.entity_id=Task.id
  AND Task.shot_id IS NOT NULL

##"""
##/*
##SELECT count(entity_type),entity_type,
##	count(attribute_name),attribute_name
## FROM EventLog
## WHERE projectname='hakkebakke'
##	and entity_type NOT IN ('Asset', 'Assetfile', 'Activity', 'Sequence', 'Note', 'ShotGroup')
##	group by entity_type, attribute_name
##*/
##
##SELECT * FROM EventLog WHERE entity_type='Shot' AND event_type = 'create' AND projectname='hakkebakke'
##
##SELECT id,old_value,new_value,entity_id,USER,created_at FROM EventLog WHERE entity_type='Shot' AND attribute_name='code' AND old_value IS NOT NULL AND projectname='hakkebakke'
##
##SELECT description,id,old_value,new_value,entity_id,USER,created_at
##FROM EventLog WHERE entity_type='Task' AND attribute_name='usernames' AND projectname='hakkebakke'
##AND NOT (old_value IS NULL AND new_value="''")
##ORDER BY id
##
##SELECT `user`, old_value,new_value,entity_id,created_at,description,id
##FROM EventLog WHERE entity_type='Task' AND attribute_name='status'
##AND projectname='hakkebakke'
##AND entity_name LIKE 'q%.%_s%.%'
##AND entity_name NOT LIKE '%xsheet'
##AND NOT (`user` = 'jo' AND new_value IN ("''","'rdy'","'wtg'"))
##AND NOT (old_value IS NULL AND new_value="''")
##AND NOT (old_value = "''" AND new_value="wtg")
##/*AND NOT (old_value IS NULL AND new_value="wtg")
##
##AND NOT (old_value = 'wtg' AND new_value iS NULL)*/
##ORDER BY id
##
##
##DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
##
##SELECT id,_thumbnail FROM VERSION WHERE projectname='knutsen' AND CODE LIKE 'q002.0%' GROUP BY shot_id ORDER BY created_at
##"""