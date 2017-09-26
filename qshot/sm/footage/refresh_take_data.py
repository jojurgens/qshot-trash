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
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.api.find import fancyfind

def refresh_takes(projectname, in_progress=True, ignore_task_status=False):
	"""Batch script to run scan_scene on takes on disk and update status, frame
	length, etc"""
	if ignore_task_status:
		LINKED_ARGS = None
	else:
		if in_progress:
			statuses = ['apr', 'hld', 'ip', 'rdy']
		else:
			statuses = ['fin']

		LINKED_ARGS = {'Task': {'conditions': [{'conditions': [['status', 'is',  statuses],
		                                                       ['step', 'is', 'shoot'],
		                                                       ['projectname', 'is', projectname],
		                                                       ['link_type', 'is', 'Shot']],
	                                     'operator': 'and'}],
	                        'operator': 'all'}}
	#print 'statuses',statuses
	if in_progress == 2:
		shots = fancyfind('Shot', projectname=projectname, joinedload=['takes']) # code='q019.0_s001.0',
	else:
		shots = fancyfind('Shot', linked=LINKED_ARGS)

	for i, s in enumerate(shots.records):
		print 'Shot %i of %i: %s' % (i+1, len(shots.records), s.code)
		takes = sorted([t for t in s.takes], key=lambda x: x.code)
		for t in takes:
			if t.status in ('Planned','planned',None,''):
				continue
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
					#do_it()
	s.commit()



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
if __name__=='__main__':
	import qshot,time
	qshot.attach_rollbar(swallow_stdout=False)
	tm = time.time()
	qshot.LoggedInUser.set_user('qshot(refresh_takes) 9258')
	if len(sys.argv)==1:
		print ('Warning: not enough arguments, using defaults')
		projectname = 'solan3'
		in_progress = True
	else:
		projectname = sys.argv[1]
		in_progress = sys.argv[2] in ('1','True')
	refresh_takes(projectname, in_progress)
	TM = int(time.time()-tm)
	if TM < 120:
		print 'Finished in %s seconds' % TM
	else:
		print 'Finished in %s minutes' % round(TM / 60, 1)
