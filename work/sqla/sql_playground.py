from __future__ import print_function
import time
import qshot
qshot.QGRID_ENTITY = False
from qshot.sql.model import *
from qshot.sql.helpers import print_query, format_query, execute
from qshot.api import resolve, find
import qshot.sql.schema as sch
from sqlalchemy.orm import undefer_group, defer, load_only

schema = sch.SCHEMA['Assetfile']

# Make sure we only join m2o columns - meaning this is on the many side of
# a one to many relationship (Shot.sequences is m2o, for example, whereas
# Sequence.shots is o2m)
relation_columns = [entry for entry in sch.SCHEMA['Assetfile'].values()
                    if entry.get('relationship') and entry['relationship_type']=='m2o']

# Use api.find to compile the query, but without executing it
gallery_find = find('Assetfile', project_id=999)

# Get the query, so that we can modify it
query = gallery_find._queryset.query

# W can save a tiny bit of time when fetching lots of data
for k in ('data','_thumbnail2','file_created', 'asset_id', 'shot_id', 'sequence_id',
          'task_id', 'take_id', 'retired', 'projectname', 'updated_by_id', 'link_code',
          'link_type','frame','created_by_id'):
	query = query.options(defer(k))

##G = Assetfile
##columns = (G.id, G.code, G.name, G.path_origin, G.name, G.type,
##           G.step, G._thumbnail, G.path, G.status, G.format,
##           G.file_modified, G.status_changed, G.file_size_pretty)
##columns = [G]
##query = Assetfile.query(*columns).filter(G.project_id==999)

for col in relation_columns:
	pjoin = col['relationship']['primaryjoin']
	print(pjoin)
	#this_table, this_col = pjoin[0]
	#other_table, other_col = pjoin[1]
	other_table_name = pjoin[1][0]
	if other_table_name not in ('Project','User','Candidate','Take'):
		other_table = TABLES[other_table_name]
		print('other_table:',other_table)
		query = query.add_columns(getattr(other_table, 'id').label('%s.id' % other_table_name),
			                      getattr(other_table, 'code').label('%s.code' % other_table_name))
		this_side = getattr(Assetfile, col['name'])
		print('this_side:',this_side)
		query = query.outerjoin(this_side)
print_query(query)

tm = time.time()
result_sqa = query.all()
print('SqlA: {0} items in {1:.2f} sec'.format(len(result_sqa), time.time()-tm))

tm = time.time()
#gallery_find._queryset.query = query
#result_api = gallery_find.execute()
result_api = execute(format_query(query))
print('API:  {0} items in {1:.2f} sec'.format(len(result_api), time.time()-tm))

tm
##
##
####TABLES[pjoin[1][0]]
####	#relcolumns.append({
####	#    #'tablename': TABLES[pjoin[1][0]],
####	#    'table': TABLES[pjoin[1][0]],
####	#    'this_side': col['name']
####	#
####	#})
####	column = rel['']
####relations
##
##gallery_find = find('Assetfile', project_id=999)
##query = gallery_find._queryset.query
##
##for rel in relcolumns:
##	table = rel['table']
##	gquery = gquery.add_columns(getattr(table, 'id').label('%s.id' % table.__tablename__),
##	                            getattr(table, 'code').label('%s.code' % table.__tablename__))
##	this_side = getattr(Assetfile, link.lower())
##	gquery = gquery.outerjoin(this_side)
##
##
##resolve('Project','big_buck_bunny')
###
##
##gquery = Assetfile.query().filter(Assetfile.projectname=='kutoppen')
##gquery2 = gquery.add_columns(Shot.id, Shot.code)
##gquery3 = gquery2.join(Assetfile.shot)
##gresult_shot = gquery3.all()
##
##gquery = Assetfile.query().filter(Assetfile.projectname=='kutoppen')
##gquery2 = gquery.add_columns(Asset.id, Asset.code)
##gquery3 = gquery2.join(Assetfile.asset)
##gresult_asset = gquery3.all()
##
##gallery_find = find('Assetfile', project_id=999)
##gquery = gallery_find._queryset.query
##
##for link in ('Asset','Shot','Task'):
##	table = TABLES[link]
##	gquery = gquery.add_columns(getattr(table, 'id').label('%s.id' % link),
##	                            getattr(table, 'code').label('%s.code' % link))
##	this_side = getattr(Assetfile, link.lower())
##	gquery = gquery.outerjoin(this_side)
##
##gallery_find._queryset.query = gquery
##shitbangs = gallery_find.execute()
##
##
##for e in shitbangs:
##	for link in ('Asset','Shot','Task'):
##		link_id   = e.__dict__.pop('%s.id' % link)
##		link_code = e.__dict__.pop('%s.code' % link)
##		link.__dict__[link.lower()] = {'entity_type': link.capitalize(),
##		                               'id': link_id, 'code': link_code}
##
##
##gquery = gquery.add_columns(Asset.id, Asset.code)
##gquery = gquery.outerjoin(Assetfile.asset)
##gquery = gquery.add_columns(Shot.id, Shot.code)
##gquery = gquery.outerjoin(Assetfile.shot)
##gresult_outer = gquery.all()
##
##
##import time
##tm = time.time()
##G = Assetfile
##
##gquery = G.query(G.id, G.code, G.path_origin).filter(G.projectname=='kutoppen')
##gquery = gquery.add_columns(getattr(Asset, 'id').label('asset.id'),
##                            getattr(Asset, 'code').label('asset.code'))
##gquery = gquery.outerjoin(G.asset)
##gquery = gquery.add_columns(getattr(Shot, 'id').label('shot.id'),
##                            getattr(Shot, 'code').label('shot.code'))
##gquery = gquery.outerjoin(G.shot)
##gresult_outer = gquery.all()
##
##print_query(gquery)
##print '{0} items in {1:.2f} sec'.format(len(gresult_outer), time.time()-tm)
##
##
##
##
##raw_input('sdskd')
##
##galleryquery = Assetfile.query(Assetfile, Shot.code)\
##                        .join(Assetfile.shot)\
##                        .filter(Assetfile.projectname=='kutoppen')
##
### SUBQUERY
##task_user_query = Task.query(Task.id)\
##                      .join(Task.users)\
##                      .filter(User.id==33)
##
##task_status_query = Task.query(Task.id).filter(Task.status=='ip')
##
##tasksquery = Task.query().filter(Task.code.like('knutsen%'),
##                                 Task.id.in_(task_user_query),
##                                 Task.id.in_(task_status_query))
##
##
##"""
##SELECT
##  Task.id,
##  Task.projectname,
##  Task.code,
##  Task.usernames
##FROM `Task`
##WHERE `Task`.retired = 0
##      AND `Task`.code LIKE 'knutsen%'
##      AND `Task`.id IN (SELECT `Task`.id AS `Task_id`
##                        FROM `Task`
##                          INNER JOIN `x_Task_User` AS `x_Task_User_1` ON `Task`.id = `x_Task_User_1`.`Task_id`
##                          INNER JOIN `User` ON `User`.id = `x_Task_User_1`.`User_id`
##                        WHERE `Task`.retired = 0
##                              AND `User`.id = 825)
##      AND `Task`.id IN (SELECT `Task`.id AS `Task_id`
##                        FROM `Task`
##                        WHERE `Task`.retired = 0
##                              AND `Task`.status = 'ip')
##
##"""
##
##
##
### Gotta learn to write these m2m queries without having to look it up!
##q = Shot.query().join(Shot.tasks)\
##				.join(Shot.assets)\
##                .join(Task2, Asset.tasks)\
##                .filter(Task.step=='anim', Task.status=='ip',
##                        Task2.step=='rig', Task2.status!='fin')
##
##q = Project.find_one(Project.code=='big_buck_bunny')
##
###print_query(q)
###result = q.first()
###result.code, result.id
##
### Find shots that have corrupt movies AND comp version
##from sqlalchemy.orm import aliased
##Movie1 = aliased(Movie)
##
##has_comp =  Shot.query(Shot.id.label('shot_id'), Shot.code.label('shot_code'),
##                       Movie.code.label('mov1_code'), Movie.status.label('mov1_status'),
##                       Movie1.code.label('mov2_code'), Movie1.status.label('mov2_status'))\
##                .join(Shot.movies)\
##                .filter(Shot.projectname=='solan3',
##                        Movie.status=='rej',
##                        Movie1.step=='comp')\
##                .group_by(Shot.id)
##
##denoise = has_comp.filter(Movie.step=='denoise')
##cleanup = has_comp.filter(Movie.step=='cleanup')
##
##q2 = Shot.query(Shot.id.label('shot_id'), Shot.code.label('shot_code'),
##                Movie.code.label('mov1_code'), Movie.status.label('mov1_status'))\
##                .join(Shot.movies)\
##                .filter(Shot.projectname=='solan3',
##                        Movie.status=='rej')\
##                .group_by(Shot.id)\
##                .order_by(Shot.code)
##
##q2_denoise = q2.filter(Shot.id.notin_([x.shot_id for x in denoise]))
##q2_cleanup = q2.filter(Shot.id.notin_([x.shot_id for x in cleanup])).group_by(Shot.id)
##
##result_denoise = q2_denoise.all()
##result_cleanup = q2_cleanup.all()
##
##
### Now get the shots that have rejected movies, but do NOT appear in list of shots
### that have comp movie. It might be possible to do this with a subquery, but let's
### figure out that later
##
##
####print_query(has_comp)
####print_query(denoise)
####print_query(cleanup)
####shots_with_comp = has_comp.all()
##
##print_query(q2)
##
##rabbit = Asset.find_one(Asset.project==project, Asset.code=='rabbit')
##q = Shot.query()\
##    .join(Shot.assets)\
##        .filter(Asset.code=='kutoppen', )\
##        .join(Shot.versions)\
##        .filter(Version.status=='purge')
##
##"""
##SELECT ...
##FROM `Version`
##LEFT OUTER JOIN `Shot` ON `Shot`.id = `Version`.shot_id
##WHERE `Version`.retired=FALSE AND `Version`.project_id=999
##"""
### -----------------------------------------------------------------------------
##q = Version.query(joinedload=['shot']).filter(Version.project==project)
##seq = Sequence.find(Sequence.project==project)[0]
##shot = seq.shots[0]
##
### Get versions, with eager loaded shots
##q = Version.query(joinedload='shot').filter(Version.shot==shot)
##print_query(q)
### -----------------------------------------------------------------------------
##
### Get specific column from Version and linked shot
##q = Version.query(S.id, S.code.label('shotname'), V.code, V.shot_id)\
##    .filter(V.shot==shot)
##print_query(q)
##"""
##SELECT `Shot`.id, `Shot`.code AS shotname, `Version`.code, `Version`.shot_id
##    FROM `Shot`, `Version`
##  WHERE `Version`.retired = FALSE
##    AND 1757 = `Version`.shot_id
##"""
##
### -----------------------------------------------------------------------------
##
### Find sequences where any of the linked shots have the tag '2d sequence'
##q = Sequence.query().filter(Sequence.projectname=='solan3')\
##    .join(Sequence.shots).filter(Shot.tagstr.like('%2d sequence%'),
##                                                 Shot.retired==False)
##print_query(q)
##print
##q = Sequence.query().filter(Sequence.projectname=='solan3',
##                            Shot.sequence_id==Sequence.id,
##                            Shot.tagstr.like('%2d sequence%'),
##                            Shot.retired==False)
##print_query(q)
##
##"""
##SELECT `Sequence`.id, `Sequence`.code, `Sequence`.created_by_str, `Sequence`.updated_by_str, `Sequence`.created_at, `Sequence`.updated_at, `Sequence`.retired, `Sequence`._thumbnail, `Sequence`._thumbnail2, `Sequence`.title, `Sequence`.description, `Sequence`.projectname, `Sequence`.status, `Sequence`.location, `Sequence`.char_names, `Sequence`.time_of_day, `Sequence`.shot_count, `Sequence`.cut_duration, `Sequence`.seconds, `Sequence`.audio, `Sequence`.seq_grouping, `Sequence`.production_order, `Sequence`.updated_by_id, `Sequence`.created_by_id, `Sequence`.project_id
##FROM `Sequence`
##	INNER JOIN `Shot` ON `Shot`.sequence_id = `Sequence`.id
##WHERE `Sequence`.retired=FALSE
##	AND `Sequence`.projectname = 'solan3'
##	AND `Shot`.tagstr LIKE '%2d sequence%'
##	AND `Shot`.retired = 0
##"""
### -----------------------------------------------------------------------------
##
### You can nest filters using ``and_`` and ``or_``:
##kutoppen = Project.find_one(Project.code=='kutoppen')
##q = Task.query().filter(Task.project==kutoppen,
##                        or_(and_(Task.step=='render',
##                                Task.status!='fin'),
##                           and_(Task.step=='comp',
##                                 Task.status=='ip')))
##"""
##SELECT `Task`.id, task.code FROM `Task`
##  WHERE `Task`.retired=False
##    AND `Task`.project_id = 999
##    AND (`Task`.step = 'render'  AND `Task`.status != 'fin'
##        OR `Task`.step = 'comp' AND `Task`.status = 'ip')
##"""
##
##
##Sequence.columns()
##"""
##SELECT `Sequence`.id, `Sequence`.code, `Sequence`.created_by_str, `Sequence`.updated_by_str, `Sequence`.created_at, `Sequence`.updated_at, `Sequence`.retired, `Sequence`._thumbnail, `Sequence`._thumbnail2, `Sequence`.title, `Sequence`.description, `Sequence`.projectname, `Sequence`.status, `Sequence`.location, `Sequence`.char_names, `Sequence`.time_of_day, `Sequence`.shot_count, `Sequence`.cut_duration, `Sequence`.seconds, `Sequence`.audio, `Sequence`.seq_grouping, `Sequence`.production_order, `Sequence`.updated_by_id, `Sequence`.created_by_id, `Sequence`.project_id
##FROM `Sequence`
##WHERE (`Sequence`.retired != 1
##       OR `Sequence`.retired IS NULL)
##	AND `Sequence`.projectname = 'kutoppen'
##	AND `Sequence`.code = 'q001.0'
##"""
### -----------------------------------------------------------------------------
### Find all shots linked to the assets this and that
##q = Shot.query().join('assets').filter(Asset.code=='rabbit',
##                                       Shot.project==project)
##print_query(q)
##
##Task.users
##from sqlalchemy.orm import aliased
##Task2 = aliased(Task)
##q = Task.query().join(Task.shot)\
##                .join(Shot.assets)\
##                .join(Task2, Asset.tasks)\
##                .filter(Task.step=='anim', Task.status=='ip',
##                        Task2.step=='rig', Task2.status!='fin')
##
##
##q = Shot.query().join(Shot.tasks)\
##				.join(Shot.assets)\
##                .join(Task2, Asset.tasks)\
##                .filter(Task.step=='anim', Task.status=='ip',
##                        Task2.step=='rig', Task2.status!='fin')
##print_query(q)
##
##"""
##SELECT `Shot`.*  FROM   `Shot`
##       INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`shot_id`
##       INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`asset_id`
##WHERE `Shot`.retired = FALSE
##       AND `Asset`.code = 'rabbit'
##       AND `Shot`.projectname = 'big_buck_bunny'
##
##"""
##
####SELECT `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.projectname, `Shot`._thumbnail, `Shot`._thumbnail2, `Shot`.id, `Shot`.seqname, `Shot`.scenename, `Shot`.shortname, `Shot`.title, `Shot`.description, `Shot`.tagstr, `Shot`.status, `Shot`.time_of_day, `Shot`.location, `Shot`.has_dialogue, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.play_in, `Shot`.play_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.rotate, `Shot`.audio, `Shot`.audio_offset, `Shot`.path_root, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_prop_anim, `Shot`.sm_puppet_count, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_vfx, `Shot`.sm_mattepaint, `Shot`.sm_custom_light, `Shot`.sm_shoot_comment, `Shot`.vfx_chromakey, `Shot`.vfx_mattepainting, `Shot`.vfx_backdrop, `Shot`.vfx_setextension, `Shot`.vfx_rigremoval, `Shot`.vfx_cg, `Shot`.vfx_tracking, `Shot`.vfx_roto, `Shot`.vfx_prep, `Shot`.vfx_comp, `Shot`.vfx_deflicker, `Shot`.vfx_5k, `Shot`.sec_per_day, `Shot`.sched_setup_time, `Shot`.sched_light_time, `Shot`.sched_unit, `Shot`.sched_date, `Shot`.sched_anim, `Shot`.sched_dop, `Shot`.shoot_started, `Shot`.shoot_finished, `Shot`.shoot_week, `Shot`.dialogue, `Shot`.dialogue_english, `Shot`.parent_id, `Shot`._cache_parent_child, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.shotgroup_id, `Shot`.sequence_id, `Shot`.scene_id
####FROM `Shot`
####	INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id`
####	INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
####WHERE (`Shot`.retired != true
####		OR `Shot`.retired IS NULL)
####	AND `Asset`.code = 'rabbit'
####	AND `Shot`.project_id = 98
##
##
##qshotsLastYear = Shot.find(and_ (Shot.cut_in != 0, Shot.cut_out != 0,
##                                 Shot.retired == 0, Shot.updated_at > '2017-03-01 00:00'))
##
##shots_lastyear = Shot.find(Shot.cut_in != None, Shot.cut_out != None, Shot.retired == 0, Shot.updated_at > '2017-03-01 00:00')
##print_query(shots_lastyear)
##
##"""
##SELECT `Sequence`.id, `Sequence`.code, `Sequence`.created_by_str, `Sequence`.updated_by_str, `Sequence`.created_at, `Sequence`.updated_at, `Sequence`.retired, `Sequence`._thumbnail, `Sequence`._thumbnail2, `Sequence`.title, `Sequence`.description, `Sequence`.projectname, `Sequence`.status, `Sequence`.location, `Sequence`.char_names, `Sequence`.time_of_day, `Sequence`.shot_count, `Sequence`.cut_duration, `Sequence`.seconds, `Sequence`.audio, `Sequence`.seq_grouping, `Sequence`.production_order, `Sequence`.updated_by_id, `Sequence`.created_by_id, `Sequence`.project_id
##FROM `Sequence`
##	INNER JOIN `Shot` ON `Shot`.sequence_id = `Sequence`.id
##WHERE (`Sequence`.retired != 1
##		OR `Sequence`.retired IS NULL)
##	AND `Sequence`.projectname = 'kutoppen'
##	AND `Sequence`.code = 'q001.0'
##"""
##q = Shot.query()\
##    .join(Shot.project)\
##        .filter(Project.code=='kutoppen', )\
##        .join(Shot.versions)\
##        .filter(Version.status=='purge')
##
##
### ------------------------------------------------------------------------------
### Find all shots in project 'kutoppen' where any version is newer than whatev
###q = Shot.query(Shot.id, Shot.code.as_, Version.code, Version.id, Version.newest)\
##Shot.query(precommit=False)\
##    .join(Shot.versions)\
##    .filter(Version.newest > '2018-01-01')\
##    .group_by(Shot.id)\
##    .order_by(Shot.code)
##
##q = Version.query()\
##           .join(Version.shot)\
##           .join(Shot.assets)\
##           .join(Asset.tasks).filter(Task.status=='ip')
##
##"""
##SELECT `Shot`.*
##FROM `Shot`
##	INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id`
##	INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
##WHERE (`Shot`.retired != TRUE
##		OR `Shot`.retired IS NULL)
##	AND `Asset`.code IN ('chinchilla', 'flyingsquirrel')
##	AND `Shot`.projectname = 'big_buck_bunny'
##
##"""
##
##
##
##
##
##q = Shot.query(Shot.id.label('shot_id'), Shot.projectname, Shot.code.label('shotname'),
##               Version.id.label('version_id'), Version.code.label('version_name'),
##               Version.newest.label('newest_frame'), Version.length.label('version_length'),
##               precommit=False)\
##    .join(Shot.versions)\
##    .filter(Version.newest > '2018-01-01')\
##        .order_by(Shot.code, Version.newest)
##
##from sqlalchemy.sql import func
##q = Shot.query(func.sum(Version.length).label("total_length"), precommit=False)\
##    .join(Shot.versions).filter(Version.newest > '2018-01-01',
##                                Version.step.in_(['preview','render','comp']))
##
##
##q = Version.query().\
##        join(Version.shot).\
##        join(Shot.assets).\
##        join(Asset.tasks).filter(Task.status=='ip')
##print_query(q)
##q = Version.query().\
##        join('shot', 'assets', 'tasks').filter(Task.status=='ip')
##
##
##"""
##SELECT `Version`.id, `Version`.code, `Version`.created_by_str, `Version`.updated_by_str, `Version`.created_at, `Version`.updated_at, `Version`.retired, `Version`.projectname, `Version`._thumbnail, `Version`._thumbnail2, `Version`.name, `Version`.shotname, `Version`.seqname, `Version`.step, `Version`.master, `Version`.layer, `Version`.status, `Version`.current, `Version`.source_in, `Version`.source_out, `Version`.length, `Version`.rotate, `Version`.path_root, `Version`.path_base, `Version`.movie_path, `Version`.audio, `Version`.audio_offset, `Version`.oldest, `Version`.newest, `Version`.days, `Version`.age_difference, `Version`.size, `Version`.comment, `Version`.tagstr, `Version`._filetypes, `Version`._id_passes, `Version`._render_passes, `Version`._errors, `Version`.missing_frameranges, `Version`.updated_by_id, `Version`.created_by_id, `Version`.project_id, `Version`.shot_id, `Version`.sequence_id, `Version`.take_id
##FROM `Version`
##	INNER JOIN `Shot` ON `Shot`.id = `Version`.shot_id
##	INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id`
##	INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
##	INNER JOIN `Task` ON `Asset`.id = `Task`.asset_id
##WHERE (`Version`.retired != true
##		OR `Version`.retired IS NULL)
##	AND `Task`.status = 'ip'
##"""
##
##
##"""
##SELECT `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.projectname, `Shot`._thumbnail, `Shot`._thumbnail2, `Shot`.id, `Shot`.seqname, `Shot`.scenename, `Shot`.shortname, `Shot`.title, `Shot`.description, `Shot`.tagstr, `Shot`.status, `Shot`.time_of_day, `Shot`.location, `Shot`.has_dialogue, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.play_in, `Shot`.play_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.rotate, `Shot`.audio, `Shot`.audio_offset, `Shot`.path_root, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_prop_anim, `Shot`.sm_puppet_count, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_vfx, `Shot`.sm_mattepaint, `Shot`.sm_custom_light, `Shot`.sm_shoot_comment, `Shot`.vfx_chromakey, `Shot`.vfx_mattepainting, `Shot`.vfx_backdrop, `Shot`.vfx_setextension, `Shot`.vfx_rigremoval, `Shot`.vfx_cg, `Shot`.vfx_tracking, `Shot`.vfx_roto, `Shot`.vfx_prep, `Shot`.vfx_comp, `Shot`.vfx_deflicker, `Shot`.vfx_5k, `Shot`.sec_per_day, `Shot`.sched_setup_time, `Shot`.sched_light_time, `Shot`.sched_unit, `Shot`.sched_date, `Shot`.sched_anim, `Shot`.sched_dop, `Shot`.shoot_started, `Shot`.shoot_finished, `Shot`.shoot_week, `Shot`.dialogue, `Shot`.dialogue_english, `Shot`.parent_id, `Shot`._cache_parent_child, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.shotgroup_id, `Shot`.sequence_id, `Shot`.scene_id
##FROM `Shot`
##	INNER JOIN `Project` ON `Shot`.project_id = `Project`.id
##	INNER JOIN `Version` ON `Shot`.id = `Version`.shot_id
##WHERE `Shot`.retired != 1
##	AND `Project`.code = 'kutoppen'
##	AND `Version`.status = 'purge'
##	ORDER BY `Shot`.code
##"""
### ------------------------------------------------------------------------------
##
####		# This also works but is more complex
####		# if this had been m2m, we would HAVE touse this
####		# o2m m2m m2o o2o
####		medias = Media.query().join(Media.version)\
####		    .filter(Version.id.in_(version_ids)).all()
####		# sql:
####		"""
####		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
####		FROM `Media`
####			INNER JOIN `x_Version_Media` AS `x_Version_Media_1` ON `Media`.id = `x_Version_Media_1`.`Media_id`
####			INNER JOIN `Version` ON `Version`.id = `x_Version_Media_1`.`Version_id`
####		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
####			AND `Version`.id IN (54)
####		"""
####
####		# easier to remember; more complex query (0.3s vs 0.002s)
####		"""
####		medias = Media.find(Media.versions.any(Version.id.in_(version_ids)))
####
####		# sql:
####		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
####		FROM `Media`
####		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
####			AND (EXISTS (SELECT 1 FROM `x_Version_Media`, `Version`
####			WHERE `Media`.id = `x_Version_Media`.`Media_id`
####				AND `Version`.id = `x_Version_Media`.`Version_id`
####			AND `Version`.id IN (54)))
####				ORDER BY `Media`.code
####		"""
####
####		# maybe do something like this:
####		"""
####		Media.find_by_relative(Media.versions, Version, Version.id.in_(version_ids))
####		Media.find_by_relative(Media.versions, Version.id.in_(version_ids)) # introspect!
####		Media.find_relation(Media.versions, Version.id.in_(version_ids))
####		Media.find_join(attr, table, expression)
####
####		# or lets monkey around
####		Media.versions.join(Version.id.in_...
####		# nah, scre it. any is easy enough, the use join internally
####
####		# for EXACT MATCH or something like that:
####
####		sess.query(Document).\
####                filter(Document.tags.any(Tag.id.in_([t.id for t in tag_list])).\
####                filter(~Document.tags.any(~Tag.id.in_([t.id for t in tag_list]))
####
####		http://docs.sqlalchemy.org/ru/latest/orm/query.html#the-query-object
####		http://permalink.gmane.org/gmane.comp.python.sqlalchemy.user/23064
####
####		...
####		alice_bob_books = Book.query.filter(Book.author.in_(all_authors)).all()
####		# NotImplementedError: in_() not yet supported for relationships.  For a simple many-to-one, use in_() against the set of foreign key values.
####
####		alice_bob_books = Book.query.filter(
####		Book.author_id.in_([ i.id for i in all_authors ])).all()  #Works.
####		http://paste.pound-python.org/show/3308/
####
####		API:
####
####		qs.find('Media', [['versions', 'in', [{'type': 'Version', 'id': 29}])
####
####
####		"""
