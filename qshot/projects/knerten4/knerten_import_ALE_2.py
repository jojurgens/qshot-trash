# -*- coding: utf-8-*-

from __future__ import division
import csv as _csv
_csv.register_dialect('google_pasted', delimiter='\t', quotechar='"')
_csv.register_dialect('google_csv', delimiter=',', quotechar='"')

from qshot import Path

def unicode_csv_reader(utf8_data, dialect='google_pasted', inject_linenumber=False, **kwargs):
	"""http://stackoverflow.com/questions/904041/reading-a-utf8-csv-file-with-python"""
	CSV = Path(utf8_data)
	read = CSV.lines()
	headers = [x for x in read[0].split('\t')]
	lines = [x.split('\t') for x in read[1:]]

	if isinstance(utf8_data, basestring):
		#import codecs
		#utf8_data = codecs.open(utf8_data, 'r', encoding='utf-8')
		utf8_data = open(utf8_data, 'r')
	csv_reader = _csv.reader(utf8_data, dialect=dialect, **kwargs)

	raw_data = [row for row in csv_reader]
	headers = raw_data[0]
	rows = []
	for i, row in enumerate(raw_data[1:]):
		cells = [cell for cell in row]
		dct = dict(zip(headers, cells))
		if inject_linenumber:
			dct['linenumber'] = i+2
		rows.append(dct)
	return rows

import qshot
from qshot import Path


# api: AIzaSyBmnSifLzFJ7QME_SRwhvwJdO1X8uDfQH8
# pip install --upgrade google-api-python-client
def read_csv(csv_path, first_row=1, mapping=None):
	reader = unicode_csv_reader(open(csv_path))

	rows = [x for x in reader]
	if first_row > 0:
		first_row -= 1
	headers = rows[first_row]
	data = [dict(zip(headers, row)) for row in rows[first_row+1:]]
	return data


def create_seqs(matches):
	db_seqs = api.find('Sequence', projectname='knerten4').to_dict()
	missing_seqs = []
	for code,(takecsv,takedb) in matches.items():
		if takecsv['Scene'] not in db_seqs:
			missing_seqs.append(takecsv['Scene'])
	print sorted(set(missing_seqs))
	from qshot.sql.model import Project, Sequence
	prj = Project.find_one(Project.code=='knerten4')
	for piss in sorted(set(missing_seqs)):
		seq = Sequence(piss, project=prj, status='rdy')
		seq.add_to_session()
		print seq
	prj.commit()


def get_new_takes():
	path = r'n:\knerten4\editorial\qshot_import\Knerten Polfarer-utf.ale'
	csvtakes_raw = unicode_csv_reader(path, inject_linenumber=True)
	csvtakes = {}
	for i, line in enumerate(csvtakes_raw):
		takename = line['Tape']
		if takename in csvtakes:
			print '\nDUPLICATE ENTRY', i+1, takename
			print csvtakes[takename]['Start'], csvtakes[takename]['End']
			print line['Start'], line['End']
			takename += ' (duplicate)'
		csvtakes[takename] = line

	import qshot.api as api
	cache = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\projects\knerten4\knerten_takes.pcl')
	if cache.exists():
		dbtakes = cache.read(pickle=True)
	else:
		dbtakes = api.find('Take',projectname='knerten4')
		dbtakes = dbtakes.extract()
		dbtakes = dict((x.code,x) for x in dbtakes)
		cache.write(dbtakes, pickle=True)

	for code, take in dbtakes.items():
		# code = A073C005_160411_R10R
		if code not in csvtakes:
			print 'db orphan ',code

	matches = {}
	orphans_csv = {}

	for code, take in csvtakes.items():
		if code not in dbtakes:
			#print 'csv orphan ',code
			orphans_csv[code] = take
		else:
			matches[code] = [take, dbtakes[code]]
	print len(orphans_csv), 'csv orphans'
	print len(matches), 'matches'

	new_takes = []
	for ale_entry in orphans_csv.values():
		tags = [x.strip() for x in ale_entry['Tags'].split(',') if x]
		if ale_entry['Circled'] == '1' and 'circled' not in [x.lower() for x in tags]:
			tags.append('circled')
		tags.append('ale_2017')
		tags = '#'.join(tags).strip()

		lens = ale_entry['Lens']
		if lens and not lens.endswith('Summicron') and not lens.endswith('mm'):
			lens += 'mm'

		takedata = dict(code        = ale_entry['Tape'],
		                #name        = ale_entry['Tape'],
		                seqname     = ale_entry['Scene'],
		                sequence_id = 2982,
		                projectname = 'knerten4',
		                project_id  = 1002,
		                shotname    = ale_entry['Shot'],
		                comment     = ale_entry['Shot Notes'],
		                description = ale_entry['Take Notes'],
		                tagstr      = tags,
		                lens        = lens,
		                status      = 'ip' if 'vfx' in tags.lower() else 'rej',
		                cut_in_tc   = ale_entry['Start'],
		                cut_out_tc  = ale_entry['End'])
		new_takes.append(takedata)

	headers = ('code', 'seqname', 'sequence_id', 'projectname', 'project_id',
	           'shotname', 'comment', 'description', 'tagstr', 'lens', 'status',
	           'cut_in_tc', 'cut_out_tc')
	import qshot.lib.prettytable as ptable
	takes_print = sorted(new_takes, key=lambda x: x['code'])
	ptable.main(headers, new_takes)
	return new_takes


def create_new_takes(new_takes):
	from qshot.sql.model import Take
	records = []
	for take_data in new_takes:
		take_record = Take(**take_data)
		take_record.add_to_session()
		records.append([take_record, take_data])
	Take.commit()

	activity_data = {'group':'knerten4_takes_ALE_import',
	                 'projectname': 'knerten4',
	                 'data': {
	                     'takes':      [(x[0].id, x[1]) for x in records],
	                     'sourcefile':  r'n:\knerten4\editorial\qshot_import\Knerten Polfarer-utf.ale'
	                     },
	                 'text': 'Create missing takes from ALE (2016-11-04) (wtf)',
	                 'project_id': 1002}

	import qshot.api.activity as api_activity
	act = api_activity.create(activity_data, commit=True)
	return records



##if __name__=='__main__':
##	takes = get_new_takes()
##	create_new_takes(takes)

if __name__=='__main__':
	import qshot.api as api
	from qshot.lib.edl import t2f
	takes = api.find('Take', projectname='knerten4')
	for t in takes:
		t.setattr('cut_in',  t2f(t.cut_in_tc, 25))
		t.setattr('cut_out', t2f(t.cut_out_tc, 25))
		length = t.cut_out - t.cut_in + 1
		t.setattr('length_real',  length)
		t.setattr('length_xsheet',  length)

	t.commit( batch_update_activity={'group':'knerten4_takes_ALE_import',
		                             'text': 'Fix 24/25 fps on takes',
		                             'project_id': 1002},
		      commit_for_real = True)