import os, warnings
if __name__=='__main__':
	# Add qshot to sys.path
	import imp, sys; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
from  _qshot_bootstrap import setup_logging
from qshot._timing import _print_table
#setup_logging(level=1)
from tripletex_import3 import *
import tripletex_import3 as trip
from tripletex_import3 import setup_ipython, update_bid_days, update_db_tasks, copy_seq_to_shot


##class TripleRow_Sabel(trip.TripleRow):
##	def __init__(self, *args, **kwargs):
##		return trip.TripleRow.__init__(self, *args, **kwargs)
##
##class TruckerTexas_Sabel(trip.TruckerTexas):
##	_classes = trip.TruckerTexas._classes.copy()
##	_classes['TripleRow'] = TripleRow_Sabel
##
##	def _ignore_row(self, row):
##		return trip.TruckerTexas._ignore_row(self, row)


def main(projectname, csv_path, entity_types=None, **kwargs):
	kwargs = {}
	update_bid_days(projectname, True)

	reader = trip.TruckerTexas('sabeltann',
	                           path=csv_path,
	                           entity_types=entity_types or ['Asset','Sequence'], # dbconfig,
	                           **kwargs)
	reader
	updates = trip.update_db_tasks('', 'sabeltann', reader.tasks,
	                               commit = True, #'qshot-dev' not in __file__,
	                               csv_path = reader._csv_path,
	                               raw_input_= trip.RAW_INPUT,
	                               preview = False,
	                               print_changes = True)
	# TODO: pass changed sequences to this function
	# FIXME: update_bid_days() is also calling copy_seq_to_shot. Do we really need to do it twice?
	trip.copy_seq_to_shot(projectname)

	if trip.RAW_INPUT:
		raw_input('Done. You can close this window now.')

if __name__=='__main__':
	import time
	print '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann')
	if os.getenv("USERNAME") == 'jo':
		#main('sabeltann', r'S:\Schedule\jo\tripletex_Sabeltann_layout.csv')
		main('sabeltann', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann'))
	else:
		try:
			main('sabeltann', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann'))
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