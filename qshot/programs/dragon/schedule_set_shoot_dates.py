import time
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
qshot.LoggedInUser.set_user('qshot sm_shoot_dates')
import qshot.sql.events
#qshot.sql.events.NO_EVENTS = True

import qshot.api.find as api_find
import qshot.sql.model as m
LINKED = {'Task': {'conditions': [{'conditions': [
                                         ['status', 'is', ['apr', 'fin']],
                                         ['step', 'is', 'shoot'],
                                         ['projectname', 'is', u'solan2'],
                                         ['link_type', 'is', 'Shot']],
                          'operator': 'and'}],
          'operator': 'all'}}

"""
NO LINKED
SELECT `Shot`.id, `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.sg, `Shot`.projectname, `Shot`.seqname, `Shot`.scenename, `Shot`.shortname, `Shot`.old_name, `Shot`._color, `Shot`.title, `Shot`.description, `Shot`.tagstr, `Shot`.status, `Shot`.priority, `Shot`.time_of_day, `Shot`.location, `Shot`.int_ext, `Shot`.has_dialogue, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.fps, `Shot`.rotate, `Shot`.audio, `Shot`.audio_offset, `Shot`.path_root, `Shot`._thumbnail, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_prop_anim, `Shot`.sm_prop_special, `Shot`.sm_puppet, `Shot`.sm_puppet_count, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_vfx, `Shot`.sm_cheese, `Shot`.sm_mattepaint, `Shot`.vfx_chromakey, `Shot`.vfx_mattepainting, `Shot`.vfx_setextension, `Shot`.vfx_rigremoval, `Shot`.vfx_cg, `Shot`.vfx_tracking, `Shot`.vfx_roto, `Shot`.vfx_prep, `Shot`.vfx_comp, `Shot`.sm_match, `Shot`.sm_anm_cuts, `Shot`.sm_anm_source, `Shot`.sm_breakdown_status, `Shot`.sched_unit, `Shot`.sched_date, `Shot`.sched_anim, `Shot`.sched_dop, `Shot`.shoot_started, `Shot`.shoot_finished, `Shot`.shoot_week, `Shot`.comp_week, `Shot`.dialogue, `Shot`.dialogue_english, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.shotgroup_id, `Shot`.sequence_id, `Shot`.scene_id, `Take_1`.id, `Take_1`.created_by_str, `Take_1`.updated_by_str, `Take_1`.created_at, `Take_1`.updated_at, `Take_1`.retired, `Take_1`.sg, `Take_1`.projectname, `Take_1`.code, `Take_1`.name, `Take_1`.description, `Take_1`.finished, `Take_1`.seqname, `Take_1`.shotname, `Take_1`.layer, `Take_1`.takenum, `Take_1`.exposures, `Take_1`.image_quality, `Take_1`.status, `Take_1`.length_full, `Take_1`.length_real, `Take_1`.length_xsheet, `Take_1`.head, `Take_1`.tail, `Take_1`.cut_in, `Take_1`.cut_out, `Take_1`.audio, `Take_1`.audio_offset, `Take_1`.animator, `Take_1`.lighting_camera, `Take_1`.camera_assistant, `Take_1`.camera, `Take_1`.lens, `Take_1`.iso, `Take_1`.aperture, `Take_1`.shutter, `Take_1`.camera_motion, `Take_1`.aspect, `Take_1`.rotate, `Take_1`.comment, `Take_1`.path_base, `Take_1`._thumbnail, `Take_1`.created, `Take_1`.local_shoot, `Take_1`.local_purged, `Take_1`.moved, `Take_1`.machine, `Take_1`.updated_by_id, `Take_1`.created_by_id, `Take_1`.project_id, `Take_1`.sequence_id, `Task_1`.id, `Task_1`.code, `Task_1`.created_by_str, `Task_1`.updated_by_str, `Task_1`.created_at, `Task_1`.updated_at, `Task_1`.retired, `Task_1`.sg, `Task_1`.projectname, `Task_1`.step, `Task_1`.status, `Task_1`.usernames, `Task_1`.start_date, `Task_1`.due_date, `Task_1`.duration, `Task_1`.bid_days, `Task_1`.remaining, `Task_1`.duration_str, `Task_1`.worked, `Task_1`.link_type, `Task_1`._thumbnail, `Task_1`._note_count, `Task_1`._metadata, `Task_1`.updated_by_id, `Task_1`.created_by_id, `Task_1`.project_id, `Task_1`.sequence_id, `Task_1`.scene_id, `Task_1`.shot_id, `Task_1`.asset_id
FROM `Shot` LEFT OUTER JOIN (`x_Shot_Take` AS `x_Shot_Take_1`
		INNER JOIN `Take` AS `Take_1` ON `Take_1`.id = `x_Shot_Take_1`.`Take_id`) ON `Shot`.id = `x_Shot_Take_1`.`Shot_id` LEFT OUTER JOIN `Task` AS `Task_1` ON `Shot`.id = `Task_1`.shot_id
WHERE (`Shot`.retired != 1 OR `Shot`.retired IS NULL)
	AND `Shot`.code = 'q002.0_s008.0'
	AND `Shot`.projectname = 'solan2'
	ORDER BY `Shot`.code

SELECT `Shot`.id, `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.sg, `Shot`.projectname, `Shot`.seqname, `Shot`.scenename, `Shot`.shortname, `Shot`.old_name, `Shot`._color, `Shot`.title, `Shot`.description, `Shot`.tagstr, `Shot`.status, `Shot`.priority, `Shot`.time_of_day, `Shot`.location, `Shot`.int_ext, `Shot`.has_dialogue, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.fps, `Shot`.rotate, `Shot`.audio, `Shot`.audio_offset, `Shot`.path_root, `Shot`._thumbnail, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_prop_anim, `Shot`.sm_prop_special, `Shot`.sm_puppet, `Shot`.sm_puppet_count, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_vfx, `Shot`.sm_cheese, `Shot`.sm_mattepaint, `Shot`.vfx_chromakey, `Shot`.vfx_mattepainting, `Shot`.vfx_setextension, `Shot`.vfx_rigremoval, `Shot`.vfx_cg, `Shot`.vfx_tracking, `Shot`.vfx_roto, `Shot`.vfx_prep, `Shot`.vfx_comp, `Shot`.sm_match, `Shot`.sm_anm_cuts, `Shot`.sm_anm_source, `Shot`.sm_breakdown_status, `Shot`.sched_unit, `Shot`.sched_date, `Shot`.sched_anim, `Shot`.sched_dop, `Shot`.shoot_started, `Shot`.shoot_finished, `Shot`.shoot_week, `Shot`.comp_week, `Shot`.dialogue, `Shot`.dialogue_english, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.shotgroup_id, `Shot`.sequence_id, `Shot`.scene_id, `Take_1`.id, `Take_1`.created_by_str, `Take_1`.updated_by_str, `Take_1`.created_at, `Take_1`.updated_at, `Take_1`.retired, `Take_1`.sg, `Take_1`.projectname, `Take_1`.code, `Take_1`.name, `Take_1`.description, `Take_1`.finished, `Take_1`.seqname, `Take_1`.shotname, `Take_1`.layer, `Take_1`.takenum, `Take_1`.exposures, `Take_1`.image_quality, `Take_1`.status, `Take_1`.length_full, `Take_1`.length_real, `Take_1`.length_xsheet, `Take_1`.head, `Take_1`.tail, `Take_1`.cut_in, `Take_1`.cut_out, `Take_1`.audio, `Take_1`.audio_offset, `Take_1`.animator, `Take_1`.lighting_camera, `Take_1`.camera_assistant, `Take_1`.camera, `Take_1`.lens, `Take_1`.iso, `Take_1`.aperture, `Take_1`.shutter, `Take_1`.camera_motion, `Take_1`.aspect, `Take_1`.rotate, `Take_1`.comment, `Take_1`.path_base, `Take_1`._thumbnail, `Take_1`.created, `Take_1`.local_shoot, `Take_1`.local_purged, `Take_1`.moved, `Take_1`.machine, `Take_1`.updated_by_id, `Take_1`.created_by_id, `Take_1`.project_id, `Take_1`.sequence_id, `Task_1`.id, `Task_1`.code, `Task_1`.created_by_str, `Task_1`.updated_by_str, `Task_1`.created_at, `Task_1`.updated_at, `Task_1`.retired, `Task_1`.sg, `Task_1`.projectname, `Task_1`.step, `Task_1`.status, `Task_1`.usernames, `Task_1`.start_date, `Task_1`.due_date, `Task_1`.duration, `Task_1`.bid_days, `Task_1`.remaining, `Task_1`.duration_str, `Task_1`.worked, `Task_1`.link_type, `Task_1`._thumbnail, `Task_1`._note_count, `Task_1`._metadata, `Task_1`.updated_by_id, `Task_1`.created_by_id, `Task_1`.project_id, `Task_1`.sequence_id, `Task_1`.scene_id, `Task_1`.shot_id, `Task_1`.asset_id
FROM `Shot`
	INNER JOIN `Task` ON `Shot`.id = `Task`.shot_id LEFT OUTER JOIN (`x_Shot_Take` AS `x_Shot_Take_1`
		INNER JOIN `Take` AS `Take_1` ON `Take_1`.id = `x_Shot_Take_1`.`Take_id`) ON `Shot`.id = `x_Shot_Take_1`.`Shot_id` LEFT OUTER JOIN `Task` AS `Task_1` ON `Shot`.id = `Task_1`.shot_id
WHERE (`Shot`.retired != 1 OR `Shot`.retired IS NULL)
	AND `Shot`.code = 'q002.0_s008.0'
	AND `Shot`.projectname = 'solan2'
	AND `Task`.status IN ('apr', 'fin')
	AND `Task`.step = 'shoot'
	AND `Task`.projectname = 'solan2'
	AND `Task`.link_type = 'Shot'
	GROUP BY `Shot`.id
	ORDER BY `Shot`.code
"""
tm = time.time()

LINKED = {'Task': {'conditions': [{'conditions': [
                                         ['status', 'is', ['ip']],
                                         ['step', 'is', 'shoot'],
                                         ['projectname', 'is', u'solan2'],
                                         ['link_type', 'is', 'Shot']],
                          'operator': 'and'}],
          'operator': 'all'}}

def take_set_shoot_dates(take):
	"""extract start and end of take shooting based on age of files"""
	versions = [v for v in take.versions if v.step=='shoot']
	if len(versions)!=1:
##		print take, versions
		return None, None
##	shoot_oldest = sorted(shoot_versions, key=lambda v: v.oldest)
##	shoot_newest = sorted(shoot_versions, key=lambda v: v.oldest)
	take.started = versions[0].oldest
	if take.status not in ('rdy','ip','hld','',None):
		take.finished = versions[0].newest
	return versions[0].oldest, versions[0].newest


STRF = '%Y-%m-%d %H.%M.%S'
def strf(date):
	if not date:
		return ''
	return date.strftime(STRF)

if __name__=='__main__':
	"""
	{or: [[shoot_started,is,Null],[shoot_started,is,'']
	"""
	shots = api_find.find('Shot',
	                      #['shoot_started','is',None],
		                  projectname='solan2',
		                  linked=LINKED,
	                      goddamn_linked_task_cocksucker = True,
		                  joinedload=['takes','tasks'])
	print 'shots', round(time.time()-tm, 3)

##	# goddamn buggy cocksucker
##	#q = shots['query'].query
##	#q = q.group_by(
##	# goddamn buggy cocksuxker fuck you
##	tasks = m.Task.find(m.Task.shot_id.in_([s.id for s in shots['records']]),
##	                    precommit=False)

	for shot in shots['records']:
	##	shot.shoot_approved = '%s / %s' % (shot.shoot_started, shot.shoot_finished)
		all_tasks = shot.tasks
		shoot_task = [t for t in shot.tasks if t.step=='shoot']
		if not shoot_task:
			continue
			shoot_task
		shoot_task = shoot_task[0]
		take_dates = []
		tm = time.time()
		takes = api_find.find('Take', ['shots>Shot.id', 'is', [shot.id]],
			                  joinedload=['versions'],
			                  precommit=False)
		if len(shot.takes) != len(takes['records']):
			print 'takes mismatch'
	##	print 'takes', round(time.time()-tm, 3)

		for take in takes['records']:
			start, end = take_set_shoot_dates(take)
			if (start, end) != (None,None):
				take_dates.append((start, take))
				take_dates.append((end, take))
		take_dates = sorted(take_dates)
		if take_dates:
			print shot.code, len(shot.takes)
			if strf(shot.shoot_started) != strf(take_dates[0][0]):
				print '   oldest  ',  strf(take_dates[0][0]), take_dates[0][1].code
				#print '   started ', strf(shot.shoot_started)
				shot.shoot_started = take_dates[0][0]
			else:
	##			print 'Same start date: %s - %s/%s' % (shot, strf(shot.shoot_started), strf(take_dates[0][0]))
				pass
			if shoot_task.status in ('fin','apr') \
				        and strf(shot.shoot_finished) != strf(take_dates[-1][0]):
				print '   newest  ',  strf(take_dates[-1][0]), take_dates[-1][1].code
				#print '   finished', strf(shot.shoot_finished)
				shot.shoot_finished = take_dates[-1][0]
			elif shoot_task.status in ('rdy','ip','hld') and take_dates[-1][0]:
				shot.shoot_finished = None
			else:
	##			print 'Same end date: %s - %s/%s' % (shot, strf(shot.shoot_finished), strf(take_dates[-1][0]))
				pass
			print '-'*80
	shots['records'][0].commit()

"""
FIXME
q002.0_s004.0 3
   oldest   2014-08-29 17.03.41 q002.0_s004.0_Test_t1
   started  2014-09-01 16.07.20
   newest   2014-09-04 16.03.11 q002.0_s004.0_anim1_t1
   finished 2014-09-04 16.29.47



"""