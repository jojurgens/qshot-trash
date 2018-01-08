# from __future__ import division - let's not trisk this without testing carefully

"""
{'conditions': None,
 'fancyfilters': -666.12345000000005,
 'include_ids': None,
 'joinedload': [],
 'linked': {'Task': {'conditions': [{'conditions': [['status', 'is',  ['ip', 'apr', 'fin', 'hld']],
                                                    ['step', 'is', 'shoot'],
                                                    ['projectname', 'is', u'solan2'],
                                                    ['link_type', 'is', 'Shot']],
                                     'operator': 'and'}],
                     'operator': 'all'}},
 'project': u'solan2',
 'sequences': [{'code': u'q018.0',
                'id': 2357L,
                'old_name': None,
                'title': u'Plosen explanation'}],
 'text_search': u''}

# fancyfilters:
['shots>Shot.id', 'is', [21997]]
['tasks', 'join', [[status, is, ['ip', 'apr', 'fin', 'hld']],
                   [step, is, shoot],
                   ['projectname', 'is', u'solan2'],
                   ['link_type', 'is', 'Shot']]
"""
# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys, time
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot.api as api
import qshot.sql.model as m

def refresh_takes(projectname, in_progress=True, ignore_task_status=False, **kwargs):
	"""Batch script to run scan_scene on takes on disk and update status, frame
	length, etc"""
	shot_query = get_shots(projectname, in_progress, ignore_task_status, **kwargs)
####	#print 'statuses',statuses
####	if in_progress == 2:
####		shots = api.find('Shot', projectname=projectname) # code='q019.0_s001.0',
####	else:
##	shot_query = api.find('Shot', projectname = projectname, qq_linked=LINKED_ARGS) # 2017-01
####	shot_query = api.QuerySet('Shot',
####	                          projectname = projectname,
####	                          qq_linked = LINKED_ARGS,
####	                          secret_argument = 'this comes from find.do_query')

	# Butt ugly hack - we need the full SqlQAlchemy objects here - at least for now
	import sqlalchemy
	query = shot_query._queryset.query.options(sqlalchemy.orm.joinedload('takes'))
	shots = query.all()
	#shots.takes
	#shots.versions

	for i, s in enumerate(shots):
		print 'Shot %i of %i: %s' % (i+1, len(shots), s.code)
		takes = sorted([t for t in s.takes], key=lambda x: x.code)
		for t in takes:
##			if t.status in ('Planned','planned',None,''):
##				continue
			print '   Take: ',t

			def do_it():
				import qshot.programs.dragon.scan_scene as scan
				scan.scan_takedir(None,
				                  database_records = {'project': s.project,
				                                      'shot': s,
				                                      'take': t},
				                  refresh_thumbnail = 'maybe',
				                  thumbnail_subprocess = False,
				                  housekeeping = True)

			if 'qshot-dev' in __file__:
				do_it()
			else:
				try:
					do_it()
				except Exception as err:
					from qshot.lib.error_handling import stacktrace
					trace = stacktrace(err)
					print '\n'.join(trace)
					print repr(err)
					report_error()
		if i % 25 == 0 and i!=0:
			s.commit()
	s.commit()

def get_shots(projectname, in_progress=True, ignore_task_status=False, **kwargs):
	if ignore_task_status:
		LINKED_ARGS = None
	else:
		if in_progress:
			task_statuses = ['apr', 'hld', 'ip', 'rdy']
		else:
			task_statuses = ['fin']

		LINKED_ARGS = {'Task': {'conditions': [{'conditions': [['status', 'is',  task_statuses],
			                                                   ['step', 'is', 'shoot'],
			                                                   ['projectname', 'is', projectname],
			                                                   ['link_type', 'is', 'Shot']],
			                             'operator': 'and'}],
			                'operator': 'all'}}
	shot_query = api.find('Shot', projectname = projectname,
	                      qq_linked=LINKED_ARGS, **kwargs)
	return shot_query



def refresh_SPECIFIC_takes_2016(take_ids): # 3.0 only
	takes = m.Take.find(m.Take.id.in_(take_ids),
	                    joinedload=['shots'])
	for t in takes:
		if not t.shots:
			print 'ORPHAN', t
			continue
		if t.status in ('Planned','planned',None,''):
			continue
		print '   Take: ',t

		def do_it():
			import qshot.programs.dragon.scan_scene as scan
			scan.scan_takedir(None,
			                  database_records = {'project': t.project,
			                                      'shot': t.shots[0],
			                                      'take': t},
			                  refresh_thumbnail = 'maybe',
			                  thumbnail_subprocess = False,
			                  housekeeping = True)
		do_it()
	m.Take.commit()

def report_error():
	import qshot.core as qs
	err = qs.ErrorLogger()
	err.report_rollbar_exception()


def set_shot_takeinfo(projectname, in_progress=False, ignore_task_status=True, **kwargs):
	shots = get_shots(projectname, in_progress, ignore_task_status, **kwargs)
	shots.takes
	shots.fetch_tasks(step='shoot')
	for s in shots: # s = shots[0]
		if s.tasks:
			assert len(s.tasks)<2
		start_times, finish_times = {}, {}
		for t in s.takes:
			start_times[t.started] = t
			finish_times[t.finished] = t
		start_times  = sorted([dt for dt in start_times.keys() if dt])
		finish_times = sorted([dt for dt in finish_times.keys() if dt])

		if start_times:
			s.setattr('shoot_started', start_times[0])
			if s.shoot_week is None and any([t.status in ('Shoot Done','Denoised','ip') for t in s.takes]):
				s.setattr('shoot_week', start_times[0].isocalendar()[1])
		else:
			s.setattr('shoot_started', None)
			s.setattr('shoot_week', None)
		if s.tasks:
			if s.tasks[0].status in ('fin','apr') and finish_times:
				s.setattr('shoot_finished', finish_times[-1])
			else:
				s.setattr('shoot_finished', None)

	shots[0].commit()



##		# Set shoot_started/shoot_finished based on first and last frames in takes
##		# Or... perhaps this should be done based on test frames as well?
##		##import qshot.programs.dragon.paths as take_paths
##		take_oldest, take_newest = {}, {}
##		for t in s.takes:
##			if t.started:
##				take_oldest[t.started] = t
##			if t.finished:
##				take_newest[t.started] = t

if __name__=='__main__':
	set_shot_takeinfo('solan3')

# 3.0 b29:
"""
def main():
	import qshot,time
	#qshot.attach_rollbar(swallow_stdout=False)
	tm = time.time()
	qshot.LoggedInUser.set_user('qshot(refresh_takes) 9258')
	if len(sys.argv)==1:
		print ('Warning: not enough arguments, using defaults')
		projectname = 'solan3'
		in_progress = True
		ignore_task_status = False
	else:
		projectname = sys.argv[1]
		in_progress = sys.argv[2] in ('1','True')
		if len(sys.argv)>3:
			ignore_task_status = sys.argv[3] in ('1','True')
		else:
			ignore_task_status = False

	refresh_takes(projectname, in_progress, ignore_task_status=ignore_task_status)
	TM = int(time.time()-tm)
	if TM < 120:
		print 'Finished in %s seconds' % TM
	else:
		print 'Finished in %s minutes' % round(TM / 60, 1)

if __name__=='__main__':
	while 1:
		main()
		time.sleep(6000)
"""
if __name__=='__main__':
	import qshot,time
	#qshot.attach_rollbar(swallow_stdout=False)
	tm = time.time()
	qshot.LoggedInUser.set_user('qshot(refresh_takes) 9258')
	#refresh_SPECIFIC_takes_2016([7131])
	#refresh_takes('solan3', ignore_task_status=True, id=[32724])
	if len(sys.argv)==1:
		print ('Warning: not enough arguments, using defaults')
		projectname = 'solan3'
		in_progress = False
		ignore_task_status = True
	else:
		projectname = sys.argv[1]
		in_progress = sys.argv[2] in ('1','True')
		ignore_task_status = len(sys.argv)==3 and sys.argv[2] in ('1','True')

	refresh_takes(projectname, in_progress, ignore_task_status)
	TM = int(time.time()-tm)
	if TM < 120:
		print 'Finished in %s seconds' % TM
	else:
		print 'Finished in %s minutes' % round(TM / 60, 1)
