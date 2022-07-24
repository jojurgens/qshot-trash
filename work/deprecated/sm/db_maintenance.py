#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import print_function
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
	print('solan_puppet_count')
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

	print(db.execute(';\n'.join(shots_w_puppets.values())))
	print(db.execute(';\n'.join(no_pupp_for_you)))

def solan_puppet_count2():
	print('solan_puppet_count')
	all_shots = api.execute('SELECT id,sm_puppet_count'
	                        ' FROM Shot WHERE project_id=1000 AND retired=0'
	                        ' AND sm_puppet_count!=0 AND sm_puppet_count IS NOT NULL')
	#all_shots = [x['id'] for x in all_shots]
	puppet_count = api.execute(
	    """SELECT Shot.id AS shot_id, COUNT(Asset_1.id) AS puppet_count, Shot.sm_puppet_count
	       FROM Shot
	       LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
	                        JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
	       WHERE Shot.project_id = 1000
	         AND Shot.retired = 0
	         AND Asset_1.retired = 0
	         AND Asset_1.type = 'char'
	       GROUP BY Shot.id""")
	all_shots_w_puppets = [x['shot_id'] for x in puppet_count]

	changes = {}
	for i, pupp in enumerate(puppet_count):
		if pupp['puppet_count'] != pupp['sm_puppet_count']:
			print ('Puppet Count %i of %i: Shot %i > %i'%((i+1), len(puppet_count),
			                                              pupp['shot_id'],pupp['puppet_count']))
			changes[pupp['shot_id']] = \
			    ('UPDATE Shot SET sm_puppet_count={puppet_count} '
			     'WHERE id={shot_id}').format(**pupp)

	no_pupp_for_you = []
	for shot in all_shots:
		if shot['id'] not in all_shots_w_puppets:
			print('no puppet', shot['id'], shot['sm_puppet_count'])
			no_pupp_for_you.append('UPDATE Shot SET sm_puppet_count=0 '
			                       'WHERE id=%i' % shot['id'])

	#connection = api.db.connect()
	for c in changes.values():
		api.execute(c)#, connection=connection, commit=False)
	for c in no_pupp_for_you:
		api.execute(c)#, connection=connection, commit=False)
	#connection.commit()
	print('done puppy')

##if __name__=='__main__':
##	solan_puppet_count()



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
	                 goddamn_linked_task_hack=True)

	print('BUILD QUERY',round(time.time()-tm, 3))
	#if shots._raw is not None:
	#	raise Exception('Already executed')
	tm = time.time()
	shots.execute()
	shots.print_query()
	print('\nSHOT EXECUTE - Found %i shots in %s sec' % (len(shots), round(time.time()-tm, 3)))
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

	shots = api.find('Shot', projectname='solan3',
	                 #qq_linked=LINKED,
	                 #seqname='q002.0',
	                 goddamn_linked_task_hack=True)
##	if shots._raw is not None:
##		raise Exception('Already executed')
##	tm = time.time()
##	shots.execute()
##	print '\nSHOT EXECUTE', round(time.time()-tm, 3)
##
##	isinstance(shots, api.entitylist.ShotList)
	#shot_records = shots
	tm = time.time()
	shots.fetch_takes()
	print('FETCH TAKES', round(time.time()-tm, 3))
	tm = time.time()
	shots.fetch_tasks()
	print('FETCH TASKS', round(time.time()-tm, 3))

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
			# WRONG, REFACTORED: this fires a query for tasks on every shot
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
					print(shoot_task[0].shotname)
					UPDATES_TASK.append({
					    'entity_type': 'Task',
					    'id': shoot_task[0].id,
					    '__code': shoot_task[0].code,
					    'usernames': usernames})

	if not UPDATES_SHOT and not UPDATES_TASK:
		print('No changes')
		return

	result_shots = db.batch_update('Shot', UPDATES_SHOT, commit_for_real=True)
	result_tasks = db.batch_update('Task', UPDATES_TASK, commit_for_real=True)

	print('SHOTS:'+pprint.pformat(result_shots))
	print('TASKS:'+pprint.pformat(result_tasks))


##def take_seqname(projectname):
##	takes = m.Take.find(m.Take.projectname==projectname, joinedload=['sequence','shots'])
##	for t in takes:
##		if not t.sequence:
##			if t.seqname:
##				if not t.shots:
##					print 'NO SHOT', t, t.seqname
##				elif t.shots[0].code[:6] != t.seqname:
##					print 'FUCK',t, t.seqname
##				else:
##					print '%s.seqname=%s' % (t, t.shots[0].seqname)
##		elif t.seqname != t.sequence.code:
##			print t, t.seqname, t.sequence
##		else:
##			if t.seqname!=t.sequence.code\
##			   or t.seqname!=t.shots[0].code[:6]\
##			   or t.seqname!=t.shots[0].seqname:
##				print '\nNOW WHAT THE FUCK'
##				print '  take',t
##				print '  t.seqname',t.seqname
##				print '  t.shot',t.shots[0]
##				print '  t.shot.seqname',t.shots[0].seqname
##				print '  t.shot.sequence',t.shots[0].sequence.code
####			else:
####				print 'ok', t.seqname==t.sequence.code==t.shots[0].code[:6], t,t.seqname,t.sequence
##
##if __name__=='__main__':
##	take_seqname('solan2')
##	print 'boo'


# From maintenance script. These ran until March 1 2018.
# Then the Grini studio shut down :-(
"""
	if 'set_sm_dop_animator' in what or what==['all']:
		PRINT('set_sm_dop_animator')
		APP.set_sm_dop_animator()
	#if 'set_sm_shoot_dates' in what or what==['all']:
	#	PRINT('set_sm_shoot_dates')
	#	import qshot.sm.footage.set_shoot_dates as setdates
	#	setdates.main()

	#if 'sm_set_hakke_shoot_week' in what or what==['all']:
	#	maint.sm_set_hakke_shoot_'week()

##	if 'set_main_take' in what or what==['all']:
##		PRINT('set_main_take')
##		import qshot.apps.sm_footage.set_main_take as maintake
##		maintake.set_main_take()

	#if 'solan_puppet_count' in what or what==['all']:
	#	#PRINT('solan_puppet_count')
	#	maint.solan_puppet_count()

	#if 'solan_set_master' in what or what==['all']:
	#	maint.solan_set_master()

	if 'refresh_takes_in_progress' in what or what==['all']:
		import qshot.sm.footage.refresh_take_data as refresh
		refresh.refresh_takes('solan3', ignore_task_status=False);

	if 'refresh_all_takes' in what or what==['all']:
		import qshot.sm.footage.refresh_take_data as refresh
		refresh.refresh_takes('solan3', ignore_task_status=True);

		import qshot.programs.dragon.scan_scene as scan
		errors = []
		results = []
		for t in self.selected:
			if 1:
				result = scan.scan_takedir(t.sourcedata,
				                           return_refactor = True,
				                           force = force,
				                           refresh_thumbnail=['maybe',True][force])
	"""
if __name__=='__main__':
	set_sm_animator_dop('solan3')
	#set_sm_shoot_weeek('solan3')