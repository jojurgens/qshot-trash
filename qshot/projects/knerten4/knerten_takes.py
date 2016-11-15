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

##def fuck_you_python_unicode(csvpath, first_row=1):
##	"""Brute force read a Google Shieeet paste"""
##	import codecs
##	f = codecs.open(csvpath, 'r', encoding='utf-8')
##	text = f.read()
##	f.close()
##
##	f = codecs.open('FITTE.txt', 'w', encoding='utf-8')
##	f.write(text)
##	f.close()
##
##	lines = [x for x in text.split('\r')]
##	headers = [x for x in lines[first_row].split('\t') if x]
##	rows = []
##	for i, line in enumerate(lines[first_row+1:]):
##		if line.strip():
##			rows.append(dict(zip(headers, [x.strip() for x in line.split('\t')])))
##
##
##	from qshot.sql.model import Asset
##	ass = Asset.find_one(Asset.id==7050)
##	ass.description = rows[0]['Description']
##
##	return rows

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

##def map_rows(entity_type, rows, mapping=None, datatypes=None):
##	if not mapping:
##		mapping = {'name':'code',
##				   'Name':'code',
##				   'Id': 'id',
##				   'ID': 'id'}
##	for row in rows:
##		for k,v in row.items():
##			if k in mapping:
##				row[mapping[k]] = row.pop(k)
##	return rows

##def map_datatypes(data, mapping):
##	for row in data:
##		for k, typ in mapping:
##			if typ=='int':
##				row[k] = int(row[k]) if row[k] else

def auto_map_types(data, divide_by=1):
	digits = list('0123456789.')
	for row in data:
		for k,v in row.items():
			if k =='id':
				row[k] = int(v)
			elif v and all([x.isdigit() for x in v]):
				row[k] = int(v) / DIVIDE_BY
			elif v and all([x in digits for x in v]):
				row[k] = float(row[k]) / DIVIDE_BY
	return data

ASSETS = True

"""
A024C001_160310_R10R	13:42:10:19	13:43:42:03	1	16	154	A: hh HTOT fra bak far mot lass - Far K.H. for lillebror B: TOT  scenen til og med Mor kommer		1	VFX, circled	Leica Summicron 75mm
A024C001_160310_R10R	13:42:10:19	13:43:42:03	1	16	154a	A: hh HTOT fra bak far mot lass - Far K.H. for lillebror - K.V. i slutt B: TOT  scenen til og med Mor kommer		1	circled	Leica Summicron 75mm

A024C002_160310_R10R	13:46:10:13	13:49:22:12	2	16	154	A: hh HTOT fra bak far mot lass - Far K.H. for lillebror B: TOT  scenen til og med Mor kommer		1	VFX, circled	Leica Summicron 75mm
A024C002_160310_R10R	13:46:10:13	13:49:22:12	2	16	154a	A: hh HTOT fra bak far mot lass - Far K.H. for lillebror - K.V. i slutt B: TOT  scenen til og med Mor kommer		1	best, circled	Leica Summicron 75mm

A070C009_160409_R10R	15:48:19:23	15:49:16:24	2	24B	409		næ lillebror føtter som klatrer i hylla. 	0		Leica Summicron 50mm
A070C009_160409_R10R	15:48:19:23	15:49:16:24	5	24B	408			1	circled	Leica Summicron 35

A068C018_160409_R10R	10:58:58:19	11:00:03:21	1	24B	401		merker på gulv tegnes bort. lillebror skyver stol. ser opp.	1	VFX, circled	Leica Summicron 25mm
A068C018_160409_R10R	10:58:58:19	11:00:03:21	3	24B	400			1	circled	Leica Summicron 75mm

A070C009_160409_R10R	15:48:19:23	15:49:16:24	5	24B	408			1	circled	Leica Summicron 35
A070C009_160409_R10R	15:48:19:23	15:49:16:24	1	24B	409		næ lillebror som klatrer i hylla	0		Leica Summicron 50mm


"""


# SHOT COMMENTS
"""
B024C016_160316_R4OS HN├å 2sk Elma og Filip i det Lillebror faller ned bak dem
A041C001_160316_R10R HTOT Lillebror sjekker glitter og lener seg bak - faller ut
A036C015_160315_R10R N├å Far i dialog med Naboen
A032C007_160314_R10R HTOT/ TOT front hele gjengen. scenene igjennom
B024C014_160316_R4OS N├å 2sk Elma og Filip er rett ved kyss i det glitteret forsvinner bak dem. Elma h├©rer lyd.
A036C016_160315_R10R N├å Far i dialog med Naboen
A032C005_160314_R10R HTOT/ TOT front hele gjengen. scenene igjennom
A035C014_160315_R10R HN├å/N├å Far og Lillebror i det Mor g├Ñr. Far h├©rer "eg kjem med Juletre"
A032C010_160314_R10R HTOT/ TOT front hele gjengen. scenene igjennom
A032C006_160314_R10R HTOT/ TOT front hele gjengen. scenene igjennom
B024C013_160316_R4OS N├å 2sk Elma og Filip er rett ved kyss i det glitteret forsvinner bak dem. Elma h├©rer lyd.
B024C012_160316_R4OS N├å 2sk Elma og Filip er rett ved kyss i det glitteret forsvinner bak dem. Elma h├©rer lyd.
A032C008_160314_R10R HTOT/ TOT front hele gjengen. scenene igjennom
B024C008_160316_R4OS HN├å 2sk Filip og Elma i sofaen. "vil du ha en pute?" glitter daler ned bak dem.
B024C009_160316_R4OS HN├å 2sk Filip og Elma i sofaen. "vil du ha en pute?" glitter daler ned bak dem.
A035C015_160315_R10R HN├å/N├å Far og Lillebror i det Mor g├Ñr. Far h├©rer "eg kjem med Juletre"
A032C009_160314_R10R HTOT/ TOT front hele gjengen. scenene igjennom
B024C010_160316_R4OS HN├å 2sk Filip og Elma i sofaen. "vil du ha en pute?" glitter daler ned bak dem.
B024C015_160316_R4OS N├å 2sk Elma og Filip er rett ved kyss i det glitteret forsvinner bak dem. Elma h├©rer lyd.
B024C011_160316_R4OS N├å 2sk Elma og Filip er rett ved kyss i det glitteret forsvinner bak dem. Elma h├©rer lyd.
UPDATES
"""

# UPDATE LENS
def update_lens():
	UPDATES = []
	for code,(takecsv,takedb) in matches.items():
		if not takedb.lens and takecsv['Lens']:#+'mm' != takedb.lens:
			lens = takecsv['Lens']
			if not lens.endswith('Summicron') and not lens.endswith('mm'):
				lens += 'mm'
			UPDATES.append({'entity_type': 'Take', 'id': takedb['id'], 'lens':lens,'__code':code})
			print "lens: %s - '%s'" % (code, lens)
	api.batch_update2(UPDATES,
	                  batch_update_activity={'group':'knerten4_takes_ALE_import',
	                                         'projectname': 'knerten4',
	                                         'text': 'Import data from ALE (2016-11-04)',
	                                         'project_id': takedb.project_id},
	                  commit_for_real = True)

def update_shot_comments(matches):
	UPDATES = []
	for code,(takecsv,takedb) in matches.items():
		if not takedb.comment and takecsv['Shot Notes']:#+'mm' != takedb.lens:
			print code, takecsv['Shot Notes']
			UPDATES.append({'entity_type': 'Take', 'id': takedb['id'],
			                'comment': takecsv['Shot Notes']})
			break

	api.batch_update2(UPDATES,
	                  batch_update_activity={'group':'knerten4_takes_ALE_import',
	                                         'projectname': 'knerten4',
	                                         'text': 'Import comments column from ALE (2016-11-04)',
	                                         'project_id': takedb.project_id},
	                  commit_for_real = True)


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

if __name__=='__main__':
	path = r'C:\qvisten_pipeline\qshot-dev\qshot\projects\knerten4\knerten_takes.csv'
	csvtakes_raw = unicode_csv_reader(path, inject_linenumber=True)
	csvtakes = {}
	for i, line in enumerate(csvtakes_raw):
		if line['Tape'] in csvtakes:
			print 'DUPLICATE ENTRY', i+1, line['Tape']
		else:
			csvtakes[line['Tape']] = line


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

	#UPDATES = []

	from qshot.sql.model import Take
	new_takes = []
	for entry in orphans_csv.values():
		tags = [x.strip() for x in entry['Tags'].split(',') if x]
		if entry['Circled'] == '1' and 'circled' not in [x.lower() for x in tags]:
			tags.append('circled')
		tags = '#'.join(tags).strip()
		lens= entry['Lens']
		if lens and not lens.endswith('Summicron') and not lens.endswith('mm'):
			lens += 'mm'
		take_data = dict(code        = entry['Scene'] + ' - ' + entry['Tape'],
		                 name        = entry['Tape'],
		                 seqname     = '000_ALL_TAKES',
		                 sequence_id = 2982,
		                 projectname = 'knerten4',
		                 project_id  = 1002,
		                 shotname    = entry['Shot'],
		                 comment     = entry['Shot Notes'],
		                 description = entry['Take Notes'],
		                 tagstr      = tags,
		                 lens        = lens,
		                 status      = 'ip' if 'vfx' in tags.lower() else 'rej',
		                 cut_in_tc  = entry['Start'],
		                 cut_out_tc = entry['End']
		                 )

		take_record = Take(**take_data)
		#take_record.add_to_session
		#new_takes.append([takedata, take_record])
		new_takes.append([take_data, take_record])

	for t,t2 in new_takes:
		print t['code'],t['seqname'], t['tagstr'], '    ',t['status']

	import qshot.api.activity as api_activity
	act = api_activity.create({'group':'knerten4_takes_ALE_import',
	                           'projectname': 'knerten4',
	                           'data': [x[0] for x in new_takes],
	                           'text': 'Create bunch of new takes from from ALE (2016-11-04)',
	                           'project_id': 1002})
	for t1, t2 in new_takes:
		t2.add_to_session()
	Take.commit()
	act = api_activity.create({'group':'knerten4_takes_ALE_import',
	                           'projectname': 'knerten4',
	                           'data': [(x[1].id, x[0]) for x in new_takes],
	                           'text': 'Create bunch of new takes from from ALE (2016-11-04) (after commit)',
	                           'project_id': 1002})

##	db_seqs = api.find('Sequence', projectname='knerten4').to_dict()
##	missing_seqs = []
##	for code,(takecsv,takedb) in matches.items():
##		if takecsv['Scene'] not in db_seqs:
##			missing_seqs.append(takecsv['Scene'])
##	print sorted(set(missing_seqs))
##	from qshot.sql.model import Project, Sequence
##	prj = Project.find_one(Project.code=='knerten4')
##	for piss in sorted(set(missing_seqs)):
##		seq = Sequence(piss, project=prj, status='rdy')
##		seq.add_to_session()
##		print seq
##	prj.commit()
##
####		if takecsv['Scene'] != takedb.seqname:
####			print 'Scene:', code, takecsv['Scene'], '---', takedb.seqname, takedb.sequence_id
####
####		if takecsv['End'] != takedb.cut_out_tc:
####			print 'end', code, takecsv['End'], '---', takedb['cut_out_tc']
##
##	api.batch_update2(UPDATES,
##	                  batch_update_activity={'group':'knerten4_takes_ALE_import',
##	                                         'projectname': 'knerten4',
##	                                         'text': 'Import description (take comments) column from ALE (2016-11-04)',
##	                                         'project_id': takedb.project_id},
##	                  commit_for_real = True)
##		#if takecsv['Tags']:
##		#	tags = takecsv['Tags'].split(',')
##		#	tags = [x.strip() for x in tags if x.strip()]
##		#	tags = '#'.join(tags).strip()
##		#	if tags != takedb['tagstr']:
##		#		print 'tags:', code, takecsv['Tags'], '---', takedb['tagstr']
##		#
##		#if takecsv['Start'] != takedb.cut_in_tc:
##		#	print 'start:', code, takecsv['Start'], '---', takedb['cut_in_tc']
##		#
##		#if takecsv['End'] != takedb.cut_out_tc:
##		#	print 'end', code, takecsv['End'], '---', takedb['cut_out_tc']
##
##
##
##	map_csv_to_qs = {'Time of Day':   'time_of_day',
##		             'Mood':          'mood',
##		             'sequence':      'code',
##		             'Water Behaviour':'water',
##		             'Scene Name':     'title',
##		             'Location':       '[ignore]',
##		             'Characters':     'assets'
##		             }
##	map_qs_to_csv = dict((v,k) for k,v in map_csv_to_qs.items())
##	merge_column = ['sequence', map_csv_to_qs['sequence']]
##
##	#seqs = map_rows('Sequence', seqs, mapping)
##	seqs = dict((x[merge_column[0]], x) for x in seqs)
##
##	if ASSETS:
##		seq_assets = {}
##		for key, entry in seqs.items():
##			entry['Characters'] = entry['Characters'].strip().replace(',',' ').replace('  ',' ')
##			assetnames = [x.strip().lower() for x in entry['Characters'].split(' ') if x.strip()]
##			print key, assetnames
##			seq_assets[key] = sorted(set(assetnames))
##
##
##	from qshot.sql.model import Sequence, Asset
##	dbseqs = Sequence.find(Sequence.projectname=='elias')
##
##	if ASSETS:
##		dbassets = Asset.find(Asset.projectname=='elias', Asset.type=='char')
##		dbassets = dict((x.code.lower(),x) for x in dbassets)
##		unknown_assets = []
##		for dbseq in dbseqs:
##			merge_value = dbseq[merge_column[1]]
##			asset_records = []#seq_assets[merge_value]
##			if merge_value in seq_assets:
##				for assname in seq_assets[merge_value]:
##					if assname in dbassets:
##						asset_records.append(dbassets[assname])
##					else:
##						print 'MISSING', dbseq.code, assname
##						unknown_assets.append((dbseq.code, assname))
##				print dbseq, seq_assets[merge_value]
##				print asset_records
##				dbseq.assets = asset_records
##		Asset.commit()
##		if unknown_assets:
##			print '\nWARNING: Unknown assets in list:'
##			print '\n'.join('{0}: {1}'.format(*x) for x in  unknown_assets)
##	else:
##		for dbseq in dbseqs:
##			merge_value = dbseq[merge_column[1]]
##			if merge_value in seqs:
##				import_entry = seqs[merge_value]
##				for qs_key in ('title',): # 'time_of_day','mood','water',
##					csv_key = map_qs_to_csv[qs_key]
##					if qs_key in Sequence.columns():
##						csv_value = import_entry[csv_key]
##						print import_entry[merge_column[0]], dbseq, qs_key, csv_value
##						dbseq[qs_key] = csv_value
##		Sequence.commit()