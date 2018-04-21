UPDATE Activity SET `group`='tripletex' WHERE CODE LIKE 'tripletex%';
UPDATE Activity SET `group`='set_solan_main_takes' WHERE CODE LIKE 'set_solan_main_takes%';
UPDATE Activity SET `group`='purge_version' WHERE CODE LIKE 'purged_version%';
UPDATE Activity SET `group`='quicktime' WHERE CODE LIKE 'quicktime_%';
UPDATE Activity SET `group`='update_sequence_tasks' WHERE CODE LIKE 'update_sequence_tasks%';
UPDATE Activity SET `group`='update_bid_days' WHERE CODE LIKE 'update_bid_days_%';
UPDATE Activity SET `group`='purge_version' WHERE CODE LIKE 'version_already_purged%';
UPDATE Activity SET `text`='' WHERE `text` IS NULL;
UPDATE Activity SET `description`='' WHERE `description` IS NULL;
SELECT COUNT(`group`), `group` FROM Activity GROUP BY `group`


SELECT *  FROM EventLog WHERE attribute_name='_thumbnail';
DELETE FROM EventLog WHERE attribute_name='_metadata';
DELETE FROM EventLog WHERE attribute_name='projectname';
DELETE FROM EventLog WHERE attribute_name='_path_meta';
DELETE FROM EventLog WHERE entity_type='Version' AND attribute_name IN ('size','age_difference','_filetypes');



SELECT entity_type, COUNT(entity_type), attribute_name, COUNT(attribute_name)
FROM eventlog GROUP BY entity_type,attribute_name ORDER BY entity_type,attribute_name


DELETE FROM eventlog WHERE attribute_name='_thumbnail';
DELETE FROM eventlog WHERE  USER = 'qshot(refresh_takes) 9257';
DELETE FROM eventlog WHERE old_value IS NULL AND new_value = "''"

SELECT  entity_type, attribute_name, COUNT(attribute_name) FROM eventlog GROUP BY entity_type, attribute_name


SELECT * FROM EventLog where entity_type='Version' AND attribute_name='path_base'

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog /*WHERE attribute_name='projectname'*/ GROUP BY entity_type, attribute_name

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog WHERE entity_type='Version' AND attribute_name='path_base' AND old_value!="''" GROUP BY entity_type, attribute_name

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog WHERE old_value="''" GROUP BY entity_type, attribute_name

DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='age_difference';
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='seqname';
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='shotname';
DELETE  FROM EventLog WHERE entity_type='Shot' AND attribute_name='seqname';
DELETE  FROM EventLog WHERE attribute_name='projectname';
DELETE  FROM EventLog WHERE entity_type='Task' AND attribute_name='projectname';
DELETE  FROM EventLog WHERE entity_type='Activity' AND attribute_name='sequence_code';

DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='path_base' AND old_value="''";
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='path_root' AND old_value="''";

"""
"""

SELECT * FROM eventlog WHERE description LIKE "%'created_by_str'%";
SELECT * FROM eventlog WHERE description LIKE "%'path_thumbnail'%";
SELECT * FROM eventlog WHERE description LIKE "%'updated_by_str'%";
SELECT * FROM eventlog WHERE description LIKE "%'updated_at'%";
SELECT * FROM eventlog WHERE description LIKE "%'created_at'%";
SELECT * FROM eventlog WHERE description LIKE "%'retired' ON %s '%s' FROM NONE TO 0%";
SELECT * FROM eventlog WHERE description LIKE "%'comment' on Task 'solan/%";
SELECT * FROM eventlog WHERE description LIKE "%on Media%";


DELETE FROM EventLog WHERE attribute_name='_thumbnail';
DELETE FROM EventLog WHERE attribute_name='_metadata';
DELETE FROM EventLog WHERE attribute_name='projectname';
DELETE FROM EventLog WHERE attribute_name='_path_meta';
DELETE FROM EventLog WHERE entity_type='Version' AND attribute_name IN ('size','age_difference','_filetypes');
/*
audio_offset
length_real
*/
SELECT entity_type, COUNT(attribute_name), attribute_name FROM EventLog GROUP BY entity_type, attribute_name ORDER BY entity_type, COUNT(attribute_name) DESC

SELECT entity_type, COUNT(entity_type), attribute_name, COUNT(attribute_name)
FROM eventlog GROUP BY entity_type,attribute_name ORDER BY entity_type,attribute_name

DELETE FROM eventlog WHERE attribute_name='_thumbnail';
DELETE FROM eventlog WHERE  USER = 'qshot(refresh_takes) 9257';
DELETE FROM eventlog WHERE old_value IS NULL AND new_value = "''"