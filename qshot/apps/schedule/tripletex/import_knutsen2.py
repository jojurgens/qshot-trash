import os, warnings
if __name__=='__main__':
	# Add qshot to sys.path
	import imp, sys; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot.apps.schedule.tripletex.importer as trip
from qshot.apps.schedule.tripletex import (setup_ipython, update_bid_days,
                                           TruckerTexas, update_db_tasks,
                                           copy_seq_to_shot)


class TripleRowKnutsen(trip.TripleRow): # tripclean.TripleRowClean
	def __init__(self, import_steps, tasks_all, task_linked_entities, users, data, row_number):
		if data[trip.NAME]=='PRE-PROD: DESIGN':
			data[trip.NAME]="ASSET: DESIGN"

		trip.TripleRow.__init__(self, import_steps, tasks_all, task_linked_entities, users, data, row_number)

class TruckerTexasKnutsen(trip.TruckerTexas):
	_classes = trip.TruckerTexas._classes.copy()
	_classes['TripleRow'] = TripleRowKnutsen

	def _ignore_row(self, row):
		if row['aktivitet navn']=="PRE-PROD: DESIGN" and row[trip.COMMENT]:
			return False
		return trip.TruckerTexas._ignore_row(self, row)


def main(projectname, csv_path, entity_types=None, **kwargs):
	kwargs = {}

	reader = TruckerTexasKnutsen('knutsen2',
	                             path=csv_path,
	                             entity_types=entity_types or ['Asset',], # dbconfig,
	                             **kwargs)

	updates = trip.update_db_tasks('', 'knutsen2', reader.tasks,
	                               commit = True, #'qshot-dev' not in __file__,
	                               csv_path = reader._csv_path,
	                               raw_input_= trip.RAW_INPUT,
	                               preview = False,
	                               print_changes = True)

	if trip.RAW_INPUT:
		raw_input('Done. You can close this window now.')

if __name__=='__main__':
	import time
	print '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'knutsen2')
	print 'Please disregard messages about no handlers being found\n'
	if os.getenv("USERNAME") == 'jo':
		#main('knutsen2', r'S:\Schedule\jo\tripletex_knutsen2_layout.csv')
		main('knutsen2', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'knutsen2'))
	else:
		try:
			main('knutsen2', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'knutsen2'))
		except Exception as err:
			print repr(err)
			print("\n\nSomething's not right. I just can't do this, sorry.\nPress Enter to quit")
			import time
			time.sleep(1)
			print ' '
			time.sleep(1)
			print ' '
			time.sleep(1)
			print ' '
			time.sleep(1)
			print 'I said I was sorry, okay?'
			time.sleep(1)
			sys.exit(0)