from __future__ import print_function
import os, warnings
if __name__=='__main__':
	# Add qshot to sys.path
	import imp, sys; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import Path
import qshot.apps.schedule.tripletex.importer as trip

class TruckerTexas(trip.TruckerTexas):
	def _ignore_row(self, row):
		return trip.TruckerTexas._ignore_row(self, row)


class SabelTripleRow(trip.TripleRow):
	def __init__(self, *args, **kwargs):
		return trip.TripleRow.__init__(self, *args, **kwargs)

TruckerTexas.__classes = {
    'TripleRow': SabelTripleRow
    }

TRIPLEDATA = [
    {'comment': 'sabeltann:1.5, villagerKjuttavigaB:1.5, villagerKjuttavigaC:1.5, villagerKjuttavigaD:1.5, villagerKjuttavigaE:1.5 #normal boring comment',
	  'entities': ['villagerkjuttavigae', 'villagerkjuttavigad', 'villagerkjuttavigac', 'sabeltann', 'villagerkjuttavigab'],
	  'hours': [1.5, 1.5, 1.5, 1.5, 1.5],
	  'total': 7.5,
	  'words_resolved': ['sabeltann:1.5', 'villagerkjuttavigab:1.5', 'villagerkjuttavigac:1.5', 'villagerkjuttavigad:1.5', 'villagerkjuttavigae:1.5'],
	},{
	  'comment': 'sabeltann:1.5, villagerKjuttavigaB:1.5, villagerKjuttavigaC:1.5, villagerKjuttavigaD:1.5, villagerKjuttavigaE:1 #normal boring comment',
	  'entities': ['villagerkjuttavigae', 'villagerkjuttavigad', 'villagerkjuttavigac', 'sabeltann', 'villagerkjuttavigab'],
	  'hours': [1.0, 1.5, 1.5, 1.5, 1.5],
	  'total': 7.0,
	  'words_resolved': ['sabeltann:1.5', 'villagerkjuttavigab:1.5', 'villagerkjuttavigac:1.5', 'villagerkjuttavigad:1.5', 'villagerkjuttavigae:1'],
	},{
	  'comment': 'sabeltann:3.5,  fishFlyingFish:4 #normal boring comment',
	  'entities': ['sabeltann', 'fishflyingfish'],
	  'hours': [3.5, 4.0],
	  'total': 7.5,
	  'words_resolved': ['sabeltann:3.5', 'fishflyingfish:4'],
	},{
	  'comment': 'sabeltann,  fishFlyingFish:4 #no hours on first',
	  'entities': ['sabeltann', 'fishflyingfish'],
	  'hours': [3.5, 4.0],
	  'total': 7.5,
	  'words_resolved': ['sabeltann', 'fishflyingfish:4'],
	},{
	  'comment': 'fishFlyingFish:1, sabeltann:3.5, villagerKahnA',
	  'entities': ['villagerkahna', 'sabeltann', 'fishflyingfish'],
	  'hours': [3.0, 3.5, 1.0],
	  'total': 7.5,
	  'words_resolved': ['fishflyingfish:1', 'sabeltann:3.5', 'villagerkahna'],
	},{
	  'comment': 'villagerKjuttavigaE # no hours',
	  'entities': ['villagerkjuttavigae'],
	  'hours': [7.5],
	  'total': 7.5,
	  'words_resolved': ['villagerkjuttavigae'],
	},{
	  'comment': 'villagerKjuttavigaE:150 # TOO MANY HOURS',
	  'entities': ['villagerkjuttavigae'],
	  'hours': [150],
	  'total': 7.5,
	  'words_resolved': ['villagerkjuttavigae:150'],
	},{
	  'comment': 'sabeltann, villagerKjuttavigaB # no hours',
	  'entities': ['sabeltann', 'villagerkjuttavigab'],
	  'hours': [3.75, 3.75],
	  'total': 7.5,
	  'words_resolved': ['sabeltann', 'villagerkjuttavigab'],
	},{
	  'comment': 'langemann # correct: 7.5',
	  'entities': ['langemann'],
	  'hours': [7.5],
	  'total': 7.5,
	  'words_resolved': ['langemann'],
	},{
	  'comment': 'langemann, sabeltann # correct: 3.75/3.75',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [3.75, 3.75],
	  'total': 7.5,
	  'words_resolved': ['langemann', 'sabeltann'],
	},{
	  'comment': 'langemann:1,   sabeltann # correct: 1.0, 6.5',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [1.0, 6.5],
	  'total': 7.5,
	  'words_resolved': ['langemann:1', 'sabeltann'],
	},{
	  'comment': 'langemann: 1,sabeltann # wrong',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [3.75, 3.75],
	  'total': 7.5,
	  'words_resolved': ['langemann:', 'sabeltann'],
	  'words_unresolved': ['1'],
	},{
	  'comment': 'langemann:1,sabeltann:1 # wrong',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [1.0, 1.0],
	  'total': 7.5,
	  'words_resolved': ['langemann:1', 'sabeltann:1'],
	},{
	  'comment': 'langemann:1-model,sabeltann # wrong',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [3.75, 3.75],
	  'total': 7.5,
	  'words_resolved': ['langemann:1-model', 'sabeltann'],
	},{
	  'comment': 'langemann:1 - model,sabeltann # correct: 1.0, 6.5',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [1.0, 6.5],
	  'total': 7.5,
	  'words_resolved': ['langemann:1', 'sabeltann'],
	  'words_unresolved': ['-', 'model'],
	},{
	  'comment': 'langemann:6 - model,sabeltann:6 # wrong math',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [6.0, 6.0],
	  'total': 7.5,
	  'words_resolved': ['langemann:6', 'sabeltann:6'],
	  'words_unresolved': ['-', 'model'],
	},{
	  'comment': 'langemann:1 - modelled hat,sabeltann - modelled shoes#correct',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [1.0, 6.5],
	  'total': 7.5,
	  'words_resolved': ['langemann:1', 'sabeltann'],
	  'words_unresolved': ['-', 'modelled', 'hat', '-', 'modelled', 'shoes'],
	},{
	  'comment': 'langemann:1-modelled hat,sabeltann - modelled shoes#wrong',
	  'entities': ['langemann', 'sabeltann'],
	  'hours': [3.75, 3.75],
	  'total': 7.5,
	  'words_resolved': ['langemann:1-modelled', 'sabeltann'],
	  'words_unresolved': ['hat', '-', 'modelled', 'shoes'],
	}]


def main(projectname, csv_path, entity_types=None, **kwargs):
	kwargs = {}
	entity_types = entity_types or ['Asset'] # dbconfig
	warnings.warn('Updating seq length and seq/shot bid days is not enabled on Sabeltann yet')

	reader = TruckerTexas('sabeltann',
	                     path=csv_path,
	                     entity_types=entity_types or ['Asset'] # dbconfig,
	                     **kwargs)
	print('{:>3} ignored entries'   .format(len(reader.logentries_ignored)))
	print('{:>3} no step entries'   .format(len(reader.logentries_no_step)))
	print('{:>3} resolved entries'  .format(len(reader.logentries_resolved)))
	print('{:>3} unresolved entries'.format(len(reader.logentries_unresolved)))
	if reader.logentries_unresolved:
		print('UNRESOLVED:\n\t','\n\t'.join(['%i - %s' % (x._row_number, x.kommentar)
		                                     for x in reader.logentries_unresolved]))

	# print stuff
	for i, entry in enumerate(reader.logentries_resolved):
		print('\n[%s] - %sh: "%s"' % (i, entry.timer, entry.kommentar))#, '(Hours/comment)'
		for t in entry._tasks:
			print('\t', dict((k, t[k]) for k in ('entity', 'step', 'hours')))

	# Put _TaskData data in a dict
	taskdict = {}
	for t in reader.tasks:
		taskdict[t.code] = dict((k, t[k]) for k in ['code','id','total_task_hours'])

	# test logentries_resolved (TripleRow entries)
	for i, row in enumerate(reader.logentries_resolved):
		##if i in TRIPLEDATA:
		assert [t.entity for t in row._task_entries] == TRIPLEDATA[i]['entities']
		assert [t.hours for t in row._task_entries] == TRIPLEDATA[i]['hours']
		assert row.timer == TRIPLEDATA[i]['total']
		assert row._words_resolved == TRIPLEDATA[i]['words_resolved']
		##else:
		ding_dang_dong = {
	        'entities': [t.entity for t in row._task_entries],
		    'hours': [t.hours for t in row._task_entries],
		    'total': row.timer,
		    'words_resolved': row._words_resolved,
		    'comment': "'%s'" % row.kommentar
		}
		if row._words_unresolved:
			ding_dang_dong['words_unresolved'] = row._words_unresolved
		for k in sorted(ding_dang_dong.keys()):
			print("\t  '%s': %s," % (k, ding_dang_dong[k]))
		print('\t},{')

	return reader

import unittest
class TripleTest(unittest.TestCase):
	def test_tripletex(self):
		testfile = Path(__file__).parent / 'tripletex_test_Sabeltann.csv'
		reader = main('sabeltann', testfile)

if __name__=='__main__':
	testfile = Path(__file__).parent / 'tripletex_test_Sabeltann.csv'
	reader = main('sabeltann', testfile)
	reader