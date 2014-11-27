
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

def refresh_takes_in_progress(in_progress=True):
	if in_progress:
		statuses = ['apr', 'hld', 'ip', 'rdy']
	else:
		statuses = ['fin']

	LINKED_ARGS = {'Task': {'conditions': [{'conditions': [['status', 'is',  statuses],
	                                                       ['step', 'is', 'shoot'],
	                                                       ['projectname', 'is', u'solan2'],
	                                                       ['link_type', 'is', 'Shot']],
                                     'operator': 'and'}],
                        'operator': 'all'}}
	print 'statuses',statuses

	shots = fancyfind('Shot', linked=LINKED_ARGS)
	import qshot.programs.dragon.scan_scene as scan
	reload(scan)

	for i, s in enumerate(shots.records):
		if s.seqname=='q200.0':
			continue
		print 'Shot %i of %i' % (i+1, len(shots.records))
		takes = sorted([t for t in s.takes], key=lambda x: x.code)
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
				              refresh_thumbnail=False,
			                  thumbnail_subprocess=False,
			                  housekeeping=True)
	s.commit()
##	print 'Done'
##	import time
##	time.sleep(25)

def main():
	import qshot,time
	tm = time.time()
	qshot.LoggedInUser.set_user('qshot(refresh_takes) 9257')
	in_progress = True
	if len(sys.argv)>1 and sys.argv[1] == 'fin':
		refresh_takes_in_progress(False)
	else:
		refresh_takes_in_progress(True)

	#refresh_takes_in_progress('qshot-dev' not in __file__)
	print 'Done', round(time.time()-tm, 3)

if __name__=='__main__':
	main()