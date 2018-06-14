import os, warnings
if __name__=='__main__':
	# Add qshot to sys.path
	import imp, sys; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import Path
import qshot.apps.schedule.tripletex_import3 as trip
from qshot.apps.schedule.tripletex_import3 import setup_ipython, update_bid_days, update_db_tasks, copy_seq_to_shot


class TruckerTexas(trip.TruckerTexas):
	def _ignore_row(self, row):
		return trip.TruckerTexas._ignore_row(self, row)


class SabelTripleRow(trip.TripleRow):
	def __init__(self, *args, **kwargs):
		return trip.TripleRow.__init__(self, *args, **kwargs)

TruckerTexas.__classes = {
    'TripleRow': SabelTripleRow
    }

def main(projectname, csv_path, entity_types=None, **kwargs):
	kwargs = {}
	entity_types = entity_types or ['Asset'] # dbconfig
	warnings.warn('Updating seq length and seq/shot bid days is not enabled on Sabeltann yet')

	reader = TruckerTexas('sabeltann',
	                     path=csv_path,
	                     entity_types=entity_types or ['Asset'] # dbconfig,
	                     **kwargs)
	for entry in reader.logentries_resolved:
		print '\n', entry.timer, "'%s'" % entry.kommentar#, '(Hours/comment)'
		for t in entry._tasks:
			print '\t', dict((k, t[k]) for k in ('entity', 'step', 'hours'))
	return reader

if __name__=='__main__':
	testfile = Path(__file__).parent / 'tripletex_test_Sabeltann.csv'
	reader = main('sabeltann', testfile)
	reader