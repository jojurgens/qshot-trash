from __future__ import print_function

import os, time
import qshot.apps.schedule.import_bid_csv as importer
from qshot.api import _fnd
from qshot.sql.model import Asset

import qshot.loggers2 as loggers
log = loggers.getLogger('qshot.ttex.update_bid')

HERE = os.path.dirname(__file__)

def _reset_db(events=False, test_timing=False):
	import qshot.sql.events as ev
	ev.NO_EVENTS2 = not events
	shutup = importer._sql_logger.level
	importer._sql_logger.setLevel(666)

	tasks = []
	if test_timing:
		tm = time.time()
		assets = _fnd('Asset', projectname='big_buck_bunny')#, code='acorn')
		assets.tasks
		log.warn('Api _fnd {} assets with {} tasks in {:.2f}s'
			     .format(len(assets), sum([len(a.tasks) for a in assets]), time.time()-tm))

	tm = time.time()
	assets = Asset.find(Asset.projectname=='big_buck_bunny',
	                    joinedload=['tasks'], precommit=False)
	log.warn('Sqa _fnd {} assets with {} tasks in {:.2f}s'
	         .format(len(assets), sum([len(a.tasks) for a in assets]), time.time()-tm))


	tm = time.time()
	for ass in assets:
		for t in ass.tasks:
			t.bid_days=time.time()
			t.remaining=time.time()
			tasks.append(t)
	Asset.commit()
	log.warn('Fuckup {} tasks in {:.2f}s'.format(len(tasks), time.time()-tm))

	tm = time.time()
	for ass in assets:
		for t in ass.tasks:
			t.bid_days=None
			t.remaining=None
			tasks.append(t)
	Asset.commit()

	log.warn('Reset {} tasks in {:.2f}s'.format(len(tasks), time.time()-tm))
	importer._sql_logger.setLevel(shutup)


def filter_function(qs_task, row):
	return qs_task.asset.code=='acorn'

if __name__=='__main__':
	tm = time.time()
	_fnd('Project', code='big_buck_bunny')
	log.info('Connected in {0:.2f}s'.format(time.time()-tm))

	tm = time.time()
	_reset_db()
	log.info('Reset db in {0:.2f}s total'.format(time.time()-tm))

##	tm = time.time()
##	_reset_db(True)
##	log.info('Reset db w/events in {0:.2f}s total'.format(time.time()-tm))

	# IMPORT BID
	importer.import_bid('big_buck_bunny',
	                    HERE+'\\bbb_1_first_bid.csv', filter_function)

	from qshot.sql.model import Asset
	tasks = Asset.find_one(Asset.projectname=='big_buck_bunny',
	                       Asset.code=='acorn').tasks # t = tasks[0]
	##expect = dict((t.name, [t.bid_days, t.worked, t.remaining]) for t in tasks)

	# Stepname;Bid;Work;Result
	# acorn_Customrig;20;0;20
	# acorn_Design;14;14;0
	# acorn_Facerig;1;0;1
	# acorn_Model;20;16;4
	# acorn_Rig;5;0;5
	# acorn_Shading;17;8,5;8,5
	# acorn_Skin;9;0;9
	# acorn_Texture;6;3;3
	# acorn_Uv;18;14,4;3,6
	expected_results = {
	    'acorn_customrig': [20, 0, 20],
	    'acorn_design': [14, 14, 0],
	    'acorn_facerig': [1, 0, 1],
	    'acorn_model': [20, 16, 4],
	    'acorn_rig': [5, 0, 5],
	    'acorn_shading': [17, 8.5, 8.5],
	    'acorn_skin': [9, 0, 9],
	    'acorn_texture': [6, 3, 3],
	    'acorn_uv': [18, 14.4, 3.6]}
	for t in tasks:
		[bid_days, worked, remaining] = expected_results[t.name]
		assert t.bid_days == bid_days
		assert t.worked == worked
		assert t.remaining == remaining

    # -------------------------------------------------------------------------
	# IMPORT BASELINE

	importer.import_bid('big_buck_bunny',
	                    HERE+'\\bbb_2_add_baseline.csv', filter_function)
	tasks = Asset.find_one(Asset.projectname=='big_buck_bunny',
	                       Asset.code=='acorn').tasks

	# Stepname;Bid;Work;Result
	# acorn_Customrig;19;10;9
	# acorn_Design;12;4;8
	# acorn_Facerig;13;2;11
	# acorn_Model;18;7;11
	# acorn_Rig;20;7;13
	# acorn_Skin;13;2;11
	# acorn_Texture;19;0;19
	# acorn_Uv;11;9;2
	expected_results = {
	    'acorn_customrig': [19, 10, 9],
	    'acorn_design': [12, 4, 8],
	    'acorn_facerig': [13, 2, 11],
	    'acorn_model': [18, 7, 11],
	    'acorn_rig': [20, 7, 13],
	    'acorn_shading': [15, 3, 12],
	    'acorn_skin': [13, 2, 11],
	    'acorn_texture': [19, 0, 19],
	    'acorn_uv': [11, 9, 2 ]}
	for t in tasks:
		[bid_days, worked, remaining] = expected_results[t.name]
		##print '\n',t
		##print [bid_days, worked, remaining]
		##print [t.bid_days, t.worked, t.remaining]
		assert t.bid_days == bid_days
		assert t.worked == worked
		assert t.remaining == remaining

	print('Fuck yeah')