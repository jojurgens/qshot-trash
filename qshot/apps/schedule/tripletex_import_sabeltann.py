import os, warnings
import tripletex_import3 as trip


class TripleSabel(trip.TruckerTexas):

	def _ignore_row(self, row):
		return trip.TruckerTexas._ignore_row(self, row)


class SabelTripleRow(trip.TripleRow):
	def __init__(self, *args, **kwargs):
		return trip.TripleRow.__init__(self, *args, **kwargs)

TripleSabel.__classes = {
    'TripleRow': SabelTripleRow
    }

def main(projectname, csv_path, entity_types=None, **kwargs):
	kwargs = {}
	entity_types = entity_types or ['Asset'] # dbconfig
	warnings.warn('Updating seq length and seq/shot bid days is not enabled on Sabeltann yet')

	reader = TripleSabel('sabeltann',
	                     path=csv_path,
	                     entity_types=entity_types or ['Asset'] # dbconfig,
	                     **kwargs)

	updates = trip.update_db_tasks('', 'sabeltann', reader.tasks,
	                               commit = True, #'qshot-dev' not in __file__,
	                               csv_path = reader._csv_path,
	                               raw_input_= RAW_INPUT,
	                               preview = False,
	                               print_changes = True)
	# todo: pass changed sequences to this function
	trip.copy_seq_to_shot(projectname)

	if RAW_INPUT:
		raw_input('Done')

if __name__=='__main__':
	import time
	if os.getenv("USERNAME") == 'jo':
		main('sabeltann', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann'))
	else:
		try:
			main('sabeltann', '%s/tripletex_%s.csv' % (trip.CSV_DIR, 'sabeltann'))
		except Exception as err:
			print repr(err)
			raw_input("\n\nSomething's not right. I just can't do this, sorry.\nPress Enter to quit")
			import time
			time.sleep(2)
			print 'I said I was sorry, okay?'
			time.sleep(2)
			sys.exit(0)