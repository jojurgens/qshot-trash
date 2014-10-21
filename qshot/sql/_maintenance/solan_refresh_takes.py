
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
#import database_config
#database_config.force_qvisten()
# ------------------------------------------------------------------------------

from qshot.api.find import fancyfind

def refresh_takes_in_progress():
	LINKED_ARGS = {'Task': {'conditions': [{'conditions': [['status', 'is',  ['rdy', 'ip', 'apr']],
		                                                   ['step', 'is', 'shoot'],
		                                                   ['projectname', 'is', u'solan2'],
		                                                   ['link_type', 'is', 'Shot']],
		                                 'operator': 'and'}],
		                    'operator': 'all'}}
	shots = fancyfind('Shot',
	                  #code='q036.0_s031.0',
		              linked=LINKED_ARGS)
	import qshot.programs.dragon.scan_scene as scan
	reload(scan)
	print scan
	for i, s in enumerate(shots.records):
		print 'Shot %i of %i' % (i+1, len(shots.records))
		takes = [t for t in s.takes]
		for t in takes:
			if t.status == 'Planned':
				continue
			print '   Take: ',t
			"""
			tits = takes = fancyfind('Take',code='q002.0_s007.0_anim1_t1')
			take = takes.records[0]
			"""
			scan.scan_takedir(None,
				              database_records={'project': s.project,
				                                'shot': s,
				                                'take': t},
				              refresh_thumbnail='maybe',
			                  thumbnail_subprocess=False)
	s.commit()
##	print 'Done'
##	import time
##	time.sleep(25)


if __name__=='__main__':
	import qshot
	qshot.LoggedInUser.set_user('qshot(refresh_takes)')
	refresh_takes_in_progress()
	print 'Done'

