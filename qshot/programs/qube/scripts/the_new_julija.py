import os, sys
SYNCPOINT_GROUP = 'TheNewJulija-2.0'

if __name__=='__main__':
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
	import _qube_bootstrap
	sys.path.pop(0)

	_qube_bootstrap.qshot_bootstrap()
	UPDATED_AFTER = _qube_bootstrap.fuck_this_shit(SYNCPOINT_GROUP, False)

import set_rendertask_status as rtask
from qshot import api
import qshot.sql.events as events

all_fucking_tasks = api.find('Task', project_id=1003, step='slap')
for t in all_fucking_tasks:
	t.setattr('status', '')

all_fucking_tasks = dict((t.shot_id, t) for t in all_fucking_tasks)

RENDER = {
    'conditions': [
        {
            'conditions': [['rendertype', 'startswith', 'render'],
                           ['rendertype', 'is_not', ('render_still', 'render_preview')]],
            'operator': 'all'
       },
       {
            'conditions': [['rendertype_override', 'startswith', 'render'],
                           ['rendertype_override', 'is_not', ('render_still', 'render_preview')]],
            'operator': 'all'
       }
   ],
   'operator': 'any'
   }

COND_ALL = {
    'conditions': [
        ['updated_at', 'larger_or_equal', '2019-06-14'],
        ['status_override', 'is_not', 'ignore'],
        ['project_id', 'is', 1003],
        RENDER
    ]
}

def do_it_baby(jobs, status):
	for j in jobs:
		task = all_fucking_tasks.get(j.shot_id)
		if task:
			task.setattr('status', status)


if __name__=='__main__':
	blocked = api.find('Renderjob', {'conditions':
		                            [['timesubmit', 'larger_or_equal', '2019-06-14'],
		                             ['status', 'is', 'blocked'],
		                             ['project_id', 'is', 1003],
		                             RENDER]})
	do_it_baby(blocked, 'rdy')


	failed = api.find('Renderjob', {'conditions':
		                            [['timecomplete', 'larger_or_equal', '2019-06-14'],
		                             ['status', 'is', 'failed'],
		                             ['project_id', 'is', 1003],
		                             RENDER]})
	do_it_baby(failed, 'tfix')


	killed = api.find('Renderjob', {'conditions':
		                            [['timecomplete', 'larger_or_equal', '2019-06-14'],
		                             ['status', 'is', 'killed'],
		                             ['project_id', 'is', 1003],
		                             RENDER]})
	do_it_baby(killed, 'smhld')


	completed = api.find('Renderjob', {'conditions':
		                               [['timecomplete', 'larger_or_equal', '2019-06-14'],
		                                ['status', 'is', 'complete'],
		                                ['project_id', 'is', 1003],
		                                RENDER]})
	do_it_baby(completed, 'view')


	pending = api.find('Renderjob', {'conditions':
		                             [['status', 'is', 'pending'],
		                              ['project_id', 'is', 1003],
		                              RENDER]})
	do_it_baby(pending, 'pend')

	running = api.find('Renderjob',{'conditions':
		                             [['status', 'is', 'running'],
		                              ['project_id', 'is', 1003],
		                              RENDER]})
	do_it_baby(running, 'run')

	import pprint
	result = running[0].commit()
	pprint.pprint(result['changed'])

# -----------------------------------------------------------------------------
# -----------------------------------------------------------------------------
# -----------------------------------------------------------------------------



# RESULTING QUERY:
"""
SELECT `renderjob`.*
FROM   `renderjob`
WHERE  `renderjob`.retired = 0
       AND `renderjob`.updated_at >= '2019-06-14'
       AND ( `renderjob`.rendertype LIKE 'render%'
             AND `renderjob`.rendertype NOT IN (
                 'render_still', 'render_preview' )
              OR `renderjob`.rendertype_override LIKE 'render%'
                 AND `renderjob`.rendertype_override NOT IN (
                     'render_still', 'render_preview' ) )
ORDER  BY `renderjob`.code
"""

# Maybe something like this:

##test = [
##    ['updated_at', 'larger_or_equal', '2019-06-13'],
##    ['project_id', 'is', 1003],
##    ['id', 'is', 303164],
##    #[
##    #    'ANY', [
##    #        [
##    #            ['rendertype', 'startswith', 'render'],
##    #            ['rendertype', 'is_not', ('render_still', 'render_preview')]
##    #        ],
##    #        [
##    #            ['rendertype_override', 'startswith', 'render'],
##    #            ['rendertype_override', 'is_not', ('render_still', 'render_preview')]
##    #        ]
##    #    ]
##    #]
##]
##test2 = [
##    ['updated_at', 'larger_or_equal', '2019-06-14'],
##    ['ANY',
##     [[['rendertype', 'startswith', 'render'],
##       ['rendertype', 'is_not', ('render_still', 'render_preview')]],
##      [['rendertype_override', 'startswith', 'render'],
##       ['rendertype_override', 'is_not', ('render_still', 'render_preview')]]]]]
##
##oh_man__so_easy =  [
##    'updated_at larger_or_equal 2019-06-14',
##    ['ANY',
##     [['rendertype startswith render',
##       ['rendertype', 'is_not', ('render_still', 'render_preview')]],
##      ['rendertype_override startswith render',
##       ['rendertype_override', 'is_not', ('render_still', 'render_preview')]]]]]


# Silly billy: need to wrap whole thing in another condition instead of just
# passing filters = [['updated_at', 'larger_or_equal', '2019-06-14'], {'conditions' ...

##COND_ALL = {
##    'conditions': [
##        #['updated_at', 'larger_or_equal', '2019-06-14'],
##        ['project_id', 'is', 1003],
##        #['name', 'contains', 'q102.0_s006.0'],
##        {'conditions':
##         [
##             {
##                 'conditions': [['rendertype', 'startswith', 'render'],
##                                ['rendertype', 'is_not', ('render_still', 'render_preview')]],
##                 'operator': 'all'
##            },
##            {
##                 'conditions': [['rendertype_override', 'startswith', 'render'],
##                                ['rendertype_override', 'is_not', ('render_still', 'render_preview')]],
##                 'operator': 'all'
##            }
##        ],
##        'operator': 'any'
##        }
##    ]
##}