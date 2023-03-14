from __future__ import print_function
import os
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot.api as api
import datetime as dt



def fucking_shotQuery():
	import datetime as dt
	today = dt.datetime.combine(dt.date.today(), dt.datetime.min.time())
	#qshot.LoggedInUser.set_user('qshot-sm_set_animator-'+qshot.__version__)

	LINKED = {'Task': {'conditions':
	                       [{'conditions': [
	                                 ['status', 'is_not', ['fin', 'apr','hld']],
	                                 ['step', 'is', 'shoot'],
	                                 ['retired', 'is', 0],
	                                 ['projectname', 'is', u'solan2'],
	                                 ['link_type', 'is', 'Shot']],
	                         'operator': 'all'}],
	                    'operator': 'all'}}
	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],

	import time
	tm = time.time()
	shots = api.find('Shot',
	                 qq_linked=LINKED,
	                 goddamn_linked_task_hack=False)
##	                 joinedload=['tasks'])#'takes',

	shots.print_query()
	print('TIME / COUNT', round(time.time()-tm, 3), '/', len(shots))
	changes = [] # shots['codes'] =
	#def has_shoot_task(s):
	#	return any((t.step=='shoot' for t in s.tasks])
	fuckers = sorted( [s for s in shots
	                   if not any([t.step=='shoot' for t in s.tasks]) ])
	overdue = sorted( [s for s in shots
	                   if s.sched_date and s.sched_date < today
	                   and s.sched_unit is not None
	                   and any([t.step=='shoot' for t in s.tasks]) ])

	wtf = [(s, s.tasks) for s in shots if s.code in [u'q004.0_s052.0',
	                                                            u'q077.0_s001.1',
	                                                            u'q128.0_s001.0',
	                                                            u'q127.0_s008.5',
	                                                            u'q092.0_s001.0',
	                                                            u'q079.0_s001.1',
	                                                            u'q069.0_s002.0']]

	print('Overdue:', len(overdue))
	print('Fuckers:', len(fuckers))

	wtf

if __name__=='__main__':
	fucking_shotQuery()