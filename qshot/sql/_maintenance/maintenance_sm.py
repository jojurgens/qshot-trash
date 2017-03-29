#!/usr/bin/python
# -*- coding: utf-8-*-
import os, sys, time
import datetime
import pprint

# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot.sql.events


def __solan_puppet_count():
	print 'solan_puppet_count'
	all_shots = db.execute('SELECT id FROM Shot where project_id=409 and retired=0')
	all_shots = [x['id'] for x in all_shots]
	puppet_count = db.execute(
	    """SELECT Shot.id AS shot_id, COUNT(Asset_1.id) AS puppet_count
	       FROM Shot
	       LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
	                        JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
	       WHERE Shot.project_id = 409
	         AND Shot.retired = 0
	         AND Asset_1.retired = 0
	         AND Asset_1.type = 'char'
	       GROUP BY Shot.id""")
	shots_w_puppets = {}
	for i, pupp in enumerate(puppet_count):
		#print ('%i of %i: Shot %i > %i'%((i+1), len(puppet_count),
		#                                 pupp['shot_id'],pupp['puppet_count']))
		shots_w_puppets[pupp['shot_id']] = \
		    ('UPDATE Shot SET sm_puppet_count={puppet_count} '
		     'WHERE id={shot_id}').format(**pupp)

	no_pupp_for_you = []
	for shot_id in all_shots:
		if shot_id not in shots_w_puppets:
			no_pupp_for_you.append('UPDATE Shot SET sm_puppet_count=0 '
			                       'WHERE id=%i' % shot_id)

	print db.execute(';\n'.join(shots_w_puppets.values()))
	print db.execute(';\n'.join(no_pupp_for_you))



# q019.0_s003.0
# q2 s16 TAKES NOT SHOWING
# q010.0_s001.6 gonna have newer denoise, wriong payback
# ORPHAN: q011.0_s009.0_anim1_t2
def __solan_set_master():
	return


def set_sm_shoot_weeek(print_=False, in_progress_only=True): # test/refactor api on this!
	qshot.LoggedInUser.set_user('qshot-set_shoot_week-'+qshot.__version__)

	LINKED = {'Task': {
	                'operator':'all',
	                   'conditions': [{
	                        'operator': 'and',
	                        'conditions': [
	                            ['step', 'is', 'shoot'],
	                            ['projectname', 'is', u'solan3'],
	                            ['link_type', 'is', 'Shot']]}]}}
	if in_progress_only:
		LINKED['Task']['conditions'][0]['conditions'].append(['status', 'is', 'ip'])

##	['>>tasks', 'is', [['status', 'is', ['ip']],
##	                   ['step', 'is', 'shoot'],
##	                   ['projectname', 'is', u'hakkebakke'],
##	                   ['link_type', 'is', 'Shot']]]

	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],
	shots = api.find('Shot', code='no not really, just connecting in order to time the queries better')
	tm = time.time()
	shots = api.find('Shot',
	                 [#['shoot_week','is','$NULL'],
	                  ['seqname','is_not','q200.0']],
	                 qq_linked=LINKED,
	                 goddamn_linked_task_cocksucker=True)

	print 'BUILD QUERY',round(time.time()-tm, 3)
	#if shots._raw is not None:
	#	raise Exception('Already executed')
	tm = time.time()
	shots.execute()
	shots.print_query()
	print '\nSHOT EXECUTE - Found %i shots in %s sec' % (len(shots), round(time.time()-tm, 3))
	if not shots:
		return

	import qshot.apps.sm_schedule.schedule_weeks_hakkebakke as weeks
	UPDATES = []
	for s in shots:
		#if s.shoot_week in (None, -99, 0, 666):
		#	UPDATES.append({'entity_type': 'Shot',
		#		            '__code': s.code,
		#		            'id': s.id,
		#		            'shoot_week': weeks.CURRENT_WEEK})
		if s.shoot_finished:
			UPDATES.append({'entity_type': 'Shot',
				            '__code': s.code,
				            'id': s.id,
				            'shoot_week': weeks.CURRENT_WEEK})
	activity = 'Set shoot week on {len_records} shots'

	if UPDATES:
		result = db.batch_update('Shot', UPDATES)




def set_sm_animator_dop(projectname, print_=False): # test/refactor api on this!
	qshot.LoggedInUser.set_user('qshot-sm_set_animator-'+qshot.__version__)

	LINKED = {'Task': {'conditions': [{'conditions': [
		                                     ['status', 'is', ['apr', 'ip', 'fin', 'hld', 'rdy']],
		                                     ['step', 'is', 'shoot'],
		                                     ['projectname', 'is', projectname],
		                                     ['link_type', 'is', 'Shot']],
		                      'operator': 'and'}],
		      'operator': 'all'}}
##	ff: [[tasks.status, is, ['apr', 'fin']],
##	     [tasks.step, is, 'shoot'],

	shots = api.find('Shot',
	                 qq_linked=LINKED,
	                 #seqname='q002.0',
	                 goddamn_linked_task_cocksucker=True)
	if shots._raw is not None:
		raise Exception('Already executed')
	tm = time.time()
	shots.execute()
	print '\nSHOT EXECUTE', round(time.time()-tm, 3)

	isinstance(shots, api.entitylist.ShotList)
	#shot_records = shots
	tm = time.time()
	shots.fetch_takes()
	print 'FETCH TAKES', round(time.time()-tm, 3)
	tm = time.time()
	shots.fetch_tasks()
	print 'FETCH TASKS', round(time.time()-tm, 3)

	UPDATES_SHOT,UPDATES_TASK = [],[]
	for shot in shots:
		take_dates = []
		##		shot_id = shot.id
		##		takes = api.find('Take',
		##		                           ['shots>Shot.id', 'is', [shot_id]],
		##		                           precommit=False) # precommit no good
		##		takes = takes.execute(True)
		##		assert len(takes) == len(shot.takes)
		##		continue

		animtakes = [t for t in shot.takes if t['layer']=='anim1']
		if not animtakes:
			animtakes = [t for t in shot.takes if t['layer']=='anim2']
			if not animtakes:
				animtakes = [t for t in shot.takes if t['animator']]

		if animtakes:
			# WRONG, REFACTORED: this fires a cocksucking query for tasks on every goddamn shot
			shoot_task = [t for t in shot.tasks if t['step']=='shoot']

			if shot.sched_anim != animtakes[0]['animator']:
				UPDATES_SHOT.append({'entity_type': 'Shot',
				                     '__code': shot.code,
				                     'id': shot.id,
				                     'sched_anim': animtakes[0]['animator']})
			if shot.sched_dop != animtakes[0]['lighting_camera']:
				UPDATES_SHOT.append({'entity_type': 'Shot',
				                     'id': shot.id,
				                     '__code': shot.code,
				                     'sched_dop': animtakes[0]['lighting_camera']})
			if shoot_task:
				usernames = '%s, %s' % (animtakes[0]['animator'],
				                        animtakes[0]['lighting_camera'])
				if usernames != shoot_task[0].usernames:
					print shoot_task[0].shotname
					UPDATES_TASK.append({
					    'entity_type': 'Task',
					    'id': shoot_task[0].id,
					    '__code': shoot_task[0].code,
					    'usernames': usernames})

	if not UPDATES_SHOT and not UPDATES_TASK:
		print 'No changes'
		return

	result_shots = db.batch_update('Shot', UPDATES_SHOT, commit_for_real=True)
	result_tasks = db.batch_update('Task', UPDATES_TASK, commit_for_real=True)

	print 'SHOTS:'+pprint.pformat(result_shots)
	print 'TASKS:'+pprint.pformat(result_tasks)

if __name__=='__main__':
	set_sm_animator_dop('solan3')
	#set_sm_shoot_weeek('solan3')