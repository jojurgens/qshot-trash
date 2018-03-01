from qshot.sql.model import *
from qshot.sql.helpers import print_query

print_query(q)

Sequence.columns()
"""
SELECT `Sequence`.id, `Sequence`.code, `Sequence`.created_by_str, `Sequence`.updated_by_str, `Sequence`.created_at, `Sequence`.updated_at, `Sequence`.retired, `Sequence`._thumbnail, `Sequence`._thumbnail2, `Sequence`.title, `Sequence`.description, `Sequence`.projectname, `Sequence`.status, `Sequence`.location, `Sequence`.char_names, `Sequence`.time_of_day, `Sequence`.shot_count, `Sequence`.cut_duration, `Sequence`.seconds, `Sequence`.audio, `Sequence`.seq_grouping, `Sequence`.production_order, `Sequence`.updated_by_id, `Sequence`.created_by_id, `Sequence`.project_id 
FROM `Sequence` 
WHERE (`Sequence`.retired != 1
       OR `Sequence`.retired IS NULL)
	AND `Sequence`.projectname = 'kutoppen'
	AND `Sequence`.code = 'q001.0'
"""

q = Sequence.query().filter(Sequence.projectname=='solan3')\
                    .join(Sequence.shots).filter(Shot.tagstr.like('%2d sequence%'),
                                                 Shot.retired==False)
"""
SELECT `Sequence`.id, `Sequence`.code, `Sequence`.created_by_str, `Sequence`.updated_by_str, `Sequence`.created_at, `Sequence`.updated_at, `Sequence`.retired, `Sequence`._thumbnail, `Sequence`._thumbnail2, `Sequence`.title, `Sequence`.description, `Sequence`.projectname, `Sequence`.status, `Sequence`.location, `Sequence`.char_names, `Sequence`.time_of_day, `Sequence`.shot_count, `Sequence`.cut_duration, `Sequence`.seconds, `Sequence`.audio, `Sequence`.seq_grouping, `Sequence`.production_order, `Sequence`.updated_by_id, `Sequence`.created_by_id, `Sequence`.project_id 
FROM `Sequence`
	INNER JOIN `Shot` ON `Shot`.sequence_id = `Sequence`.id 
WHERE `Sequence`.retired != 1
	AND `Sequence`.projectname = 'solan3'
	AND `Shot`.tagstr LIKE '%2d sequence%'
	AND `Shot`.retired = 0
"""

qshotsLastYear = Shot.find(and_ (Shot.cut_in != 0, Shot.cut_out != 0, Shot.retired == 0, Shot.updated_at > '2017-03-01 00:00'))

shots_lastyear = Shot.find(Shot.cut_in != None, Shot.cut_out != None, Shot.retired == 0, Shot.updated_at > '2017-03-01 00:00')
print_query(shots_lastyear)

"""
SELECT `Sequence`.id, `Sequence`.code, `Sequence`.created_by_str, `Sequence`.updated_by_str, `Sequence`.created_at, `Sequence`.updated_at, `Sequence`.retired, `Sequence`._thumbnail, `Sequence`._thumbnail2, `Sequence`.title, `Sequence`.description, `Sequence`.projectname, `Sequence`.status, `Sequence`.location, `Sequence`.char_names, `Sequence`.time_of_day, `Sequence`.shot_count, `Sequence`.cut_duration, `Sequence`.seconds, `Sequence`.audio, `Sequence`.seq_grouping, `Sequence`.production_order, `Sequence`.updated_by_id, `Sequence`.created_by_id, `Sequence`.project_id 
FROM `Sequence`
	INNER JOIN `Shot` ON `Shot`.sequence_id = `Sequence`.id 
WHERE (`Sequence`.retired != 1
		OR `Sequence`.retired IS NULL)
	AND `Sequence`.projectname = 'kutoppen'
	AND `Sequence`.code = 'q001.0'
"""
q = Shot.query().join(Shot.project).filter(Project.code=='kutoppen', ).join(Shot.versions).filter(Version.status=='purge')


# ------------------------------------------------------------------------------
# Find all shots in project 'kutoppen' where any version is newer than whatev
#q = Shot.query(Shot.id, Shot.code.as_, Version.code, Version.id, Version.newest)\
q = Shot.query(precommit=False)\
        .join(Shot.versions)\
        .filter(Version.newest > '2018-01-01')\
        .group_by(Shot.id)\
	    .order_by(Shot.code)


q = Shot.query(Shot.id.label('shot_id'), Shot.projectname, Shot.code.label('shotname'), 
               Version.id.label('version_id'), Version.code.label('version_name'), 
               Version.newest.label('newest_frame'), Version.length.label('version_length'), 
               precommit=False)\
    .join(Shot.versions)\
        .filter(Version.newest > '2018-01-01')\
        .order_by(Shot.code, Version.newest)

from sqlalchemy.sql import func
q = Shot.query(func.sum(Version.length).label("total_length"), precommit=False)\
    .join(Shot.versions).filter(Version.newest > '2018-01-01',
                                Version.step.in_(['preview','render','comp']))



                                   
"""
SELECT `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.projectname, `Shot`._thumbnail, `Shot`._thumbnail2, `Shot`.id, `Shot`.seqname, `Shot`.scenename, `Shot`.shortname, `Shot`.title, `Shot`.description, `Shot`.tagstr, `Shot`.status, `Shot`.time_of_day, `Shot`.location, `Shot`.has_dialogue, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.play_in, `Shot`.play_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.rotate, `Shot`.audio, `Shot`.audio_offset, `Shot`.path_root, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_prop_anim, `Shot`.sm_puppet_count, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_vfx, `Shot`.sm_mattepaint, `Shot`.sm_custom_light, `Shot`.sm_shoot_comment, `Shot`.vfx_chromakey, `Shot`.vfx_mattepainting, `Shot`.vfx_backdrop, `Shot`.vfx_setextension, `Shot`.vfx_rigremoval, `Shot`.vfx_cg, `Shot`.vfx_tracking, `Shot`.vfx_roto, `Shot`.vfx_prep, `Shot`.vfx_comp, `Shot`.vfx_deflicker, `Shot`.vfx_5k, `Shot`.sec_per_day, `Shot`.sched_setup_time, `Shot`.sched_light_time, `Shot`.sched_unit, `Shot`.sched_date, `Shot`.sched_anim, `Shot`.sched_dop, `Shot`.shoot_started, `Shot`.shoot_finished, `Shot`.shoot_week, `Shot`.dialogue, `Shot`.dialogue_english, `Shot`.parent_id, `Shot`._cache_parent_child, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.shotgroup_id, `Shot`.sequence_id, `Shot`.scene_id 
FROM `Shot`
	INNER JOIN `Project` ON `Shot`.project_id = `Project`.id
	INNER JOIN `Version` ON `Shot`.id = `Version`.shot_id 
WHERE `Shot`.retired != 1
	AND `Project`.code = 'kutoppen'
	AND `Version`.status = 'purge'
	ORDER BY `Shot`.code
"""
# ------------------------------------------------------------------------------

##		# This also works but is more complex
##		# if this had been m2m, we would HAVE touse this
##		# o2m m2m m2o o2o
##		medias = Media.query().join(Media.version)\
##		    .filter(Version.id.in_(version_ids)).all()
##		# sql:
##		"""
##		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
##		FROM `Media`
##			INNER JOIN `x_Version_Media` AS `x_Version_Media_1` ON `Media`.id = `x_Version_Media_1`.`Media_id`
##			INNER JOIN `Version` ON `Version`.id = `x_Version_Media_1`.`Version_id`
##		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
##			AND `Version`.id IN (54)
##		"""
##
##		# easier to remember; more complex query (0.3s vs 0.002s)
##		"""
##		medias = Media.find(Media.versions.any(Version.id.in_(version_ids)))
##
##		# sql:
##		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
##		FROM `Media`
##		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
##			AND (EXISTS (SELECT 1 FROM `x_Version_Media`, `Version`
##			WHERE `Media`.id = `x_Version_Media`.`Media_id`
##				AND `Version`.id = `x_Version_Media`.`Version_id`
##			AND `Version`.id IN (54)))
##				ORDER BY `Media`.code
##		"""
##
##		# maybe do something like this:
##		"""
##		Media.find_by_relative(Media.versions, Version, Version.id.in_(version_ids))
##		Media.find_by_relative(Media.versions, Version.id.in_(version_ids)) # introspect!
##		Media.find_relation(Media.versions, Version.id.in_(version_ids))
##		Media.find_join(attr, table, expression)
##
##		# or lets monkey around
##		Media.versions.join(Version.id.in_...
##		# nah, scre it. any is easy enough, the use join internally
##
##		# for EXACT MATCH or something like that:
##
##		sess.query(Document).\
##                filter(Document.tags.any(Tag.id.in_([t.id for t in tag_list])).\
##                filter(~Document.tags.any(~Tag.id.in_([t.id for t in tag_list]))
##
##		http://docs.sqlalchemy.org/ru/latest/orm/query.html#the-query-object
##		http://permalink.gmane.org/gmane.comp.python.sqlalchemy.user/23064
##
##		...
##		alice_bob_books = Book.query.filter(Book.author.in_(all_authors)).all()
##		# NotImplementedError: in_() not yet supported for relationships.  For a simple many-to-one, use in_() against the set of foreign key values.
##
##		alice_bob_books = Book.query.filter(
##		Book.author_id.in_([ i.id for i in all_authors ])).all()  #Works.
##		http://paste.pound-python.org/show/3308/
##
##		API:
##
##		qs.find('Media', [['versions', 'in', [{'type': 'Version', 'id': 29}])
##
##
##		"""
