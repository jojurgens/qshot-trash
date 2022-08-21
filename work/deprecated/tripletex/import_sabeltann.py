from __future__ import print_function
import os, warnings
from qshot.qsix import raw_input
if __name__=='__main__':
	# Add qshot to sys.path
	import imp, sys; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot._timing import _print_table
import qshot.apps.schedule.tripletex.importer as trip
from qshot.apps.schedule.tripletex import (setup_ipython, update_bid_days,
                                           TruckerTexas, update_db_tasks,
                                           copy_seq_to_shot)


def main(projectname, csv_path, entity_types=None, **kwargs):
	kwargs = {}
	trip.update_bid_days(projectname, True)
	if qshot.DEV:
		from qshot._timing import _print_table
		_print_table('shots', trip.TIMING)

	reader = trip.TruckerTexas('sabeltann',
	                           path=csv_path,
	                           entity_types=entity_types or ['Asset','Sequence'], # dbconfig,
	                           **kwargs)

	updates = trip.update_db_tasks('', 'sabeltann', reader.tasks,
	                               commit = True, #not qshot.DEV,
	                               csv_path = reader._csv_path,
	                               raw_input_= trip.RAW_INPUT,
	                               preview = False,
	                               print_changes = True)

	# TODO: pass changed sequences to this function
	# FIXME: update_bid_days() is also calling copy_seq_to_shot. Do we really
	#        need to do it twice?
	trip.copy_seq_to_shot(projectname)

	if trip.RAW_INPUT:
		raw_input('Done. You can close this window now.')

def run(*x):
	import time
	print('%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann'))
	if os.getenv("USERNAME").lower() == 'jo':
		#main('sabeltann', r'S:\Schedule\jo\tripletex_Sabeltann_layout.csv')
		main('sabeltann', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann'))
	else:
		try:
			main('sabeltann', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann'))
		except Exception as err:
			print(repr(err))
			print("\n\nSomething's not right. I just can't do this, sorry.\nPress Enter to quit")
			import time
			time.sleep(1)
			print(' ')
			time.sleep(1)
			print(' ')
			time.sleep(1)
			print(' ')
			time.sleep(1)
			print('I said I was sorry, okay?')
			time.sleep(1)
			sys.exit(0)

if __name__=='__main__':
	run()
	#import cProfile
	#cProfile.run("run()", filename=r"C:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\tripletex.prof")
	#os.system(r"C:\Python27\Scripts\runsnake.exe C:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\tripletex.prof")
	##profile = True
	##RUN()