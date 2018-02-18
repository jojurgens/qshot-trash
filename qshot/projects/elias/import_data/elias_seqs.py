# -*- coding: utf-8-*-

from __future__ import division
import csv
csv.register_dialect('google_pasted', delimiter='\t', quotechar='"')
csv.register_dialect('google_csv', delimiter=',', quotechar='"')

from qshot import Path

def unicode_csv_reader(utf8_data, dialect='google_pasted', **kwargs):
	"""http://stackoverflow.com/questions/904041/reading-a-utf8-csv-file-with-python"""
	CSV = Path(utf8_data)
	read = CSV.lines()
	headers = [x for x in read[0].split('\t')]
	lines = [x.split('\t') for x in read[1:]]

	if isinstance(utf8_data, basestring):
		#import codecs
		#utf8_data = codecs.open(utf8_data, 'r', encoding='utf-8')
		utf8_data = open(utf8_data, 'r')
	csv_reader = csv.reader(utf8_data, dialect=dialect, **kwargs)

	raw_data = [row for row in csv_reader]
	headers = raw_data[0]
	rows = []
	for row in raw_data[1:]:
		cells = [cell for cell in row]
		row = dict(zip(headers, cells))
		rows.append(row)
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

if __name__=='__main__':
	csvpath = r'C:\qvisten_pipeline\qshot-dev\qshot\apps\csv_import\elias_seqs.csv'
	seqs = unicode_csv_reader(csvpath)

	map_csv_to_qs = {'Time of Day':   'time_of_day',
	                 'Mood':          'mood',
	                 'sequence':      'code',
	                 'Water Behaviour':'water',
	                 'Scene Name':     'title',
	                 'Location':       '[ignore]',
	                 'Characters':     'assets'
	                 }
	map_qs_to_csv = dict((v,k) for k,v in map_csv_to_qs.items())
	merge_column = ['sequence', map_csv_to_qs['sequence']]

	#seqs = map_rows('Sequence', seqs, mapping)
	seqs = dict((x[merge_column[0]], x) for x in seqs)

	if ASSETS:
		seq_assets = {}
		for key, entry in seqs.items():
			entry['Characters'] = entry['Characters'].strip().replace(',',' ').replace('  ',' ')
			assetnames = [x.strip().lower() for x in entry['Characters'].split(' ') if x.strip()]
			print key, assetnames
			seq_assets[key] = sorted(set(assetnames))


	from qshot.sql.model import Sequence, Asset
	dbseqs = Sequence.find(Sequence.projectname=='elias')

	if ASSETS:
		dbassets = Asset.find(Asset.projectname=='elias', Asset.type=='char')
		dbassets = dict((x.code.lower(),x) for x in dbassets)
		unknown_assets = []
		for dbseq in dbseqs:
			merge_value = dbseq[merge_column[1]]
			asset_records = []#seq_assets[merge_value]
			if merge_value in seq_assets:
				for assname in seq_assets[merge_value]:
					if assname in dbassets:
						asset_records.append(dbassets[assname])
					else:
						print 'MISSING', dbseq.code, assname
						unknown_assets.append((dbseq.code, assname))
				print dbseq, seq_assets[merge_value]
				print asset_records
				dbseq.assets = asset_records
		Asset.commit()
		if unknown_assets:
			print '\nWARNING: Unknown assets in list:'
			print '\n'.join('{0}: {1}'.format(*x) for x in  unknown_assets)
	else:
		for dbseq in dbseqs:
			merge_value = dbseq[merge_column[1]]
			if merge_value in seqs:
				import_entry = seqs[merge_value]
				for qs_key in ('title',): # 'time_of_day','mood','water',
					csv_key = map_qs_to_csv[qs_key]
					if qs_key in Sequence.columns():
						csv_value = import_entry[csv_key]
						print import_entry[merge_column[0]], dbseq, qs_key, csv_value
						dbseq[qs_key] = csv_value
		Sequence.commit()

""""
WARNING: Unknown assets in list:
q016.0: Kµb
q025.0: Torre
q027.0: vannslanger
q030.0: Grµbben
q033.0: Haakon
q063.0: Hurtigrutea
q090.5: duppe berit

q016.0: Kµb
q025.0: Torre
q027.0: vannslanger
q030.0: Grabben
q033.0: Storehavn
"""


"""
mysql_hostname: qman.qvisten.no:3306 - user: Qshot_root

q076.0 ['kula', 'grabben', 'hurtigruten']
q039.0 ['krana', 'elias_city', 'duppe', 'kjapp', 'gaapaa', 'lilleblink', 'sjarke']
q074.0 ['duppe']
q050.0 ['elias_city', 'vaaghals', 'kula', 'grabben', 'torre']
q065.0 ['elias_city', 'stella', 'krana', 'kjapp', 'duppe', 'sjarke', 'traale', 'lilleblink']
q016.8 ['elias_lunvik', 'klaeb', 'klure', 'duppe', 'kjapp']
q061.0 ['elias_city', 'stella']
q016.0 ['elias_lunvik', 'stella', 'berit', 'racer', 'recer', 'bajas', 'traale', 'k\xe6b', 'klure']
q063.0 ['klaeb', 'klure', 'hurtigrutea', 'stella', 'elias_city']
q048.4 ['elias_city', 'vaaghals']
q021.0 ['elias_lunvik', 'hurtigruten', 'gaapaa']
q048.2 ['elias_city', 'vaaghals', 'lille_grave', 'vesle_boret']
q048.0 ['elias_city', 'vaaghals']
q010.0 ['klaeb', 'klure', 'krana', 'elias_lunvik', 'kjapp', 'duppe', 'lilleblink', 'krabbe']
q023.0 ['elias_city', 'hurtigruten', 'boyvind']
q025.0 ['elias_city', 'torre', 'arbeidsbaater', 'fiskebaat', 'kran_leif_juster', 'cabincruiser', 'spanskebaater']
q012.5 ['traale', 'elias_lunvik', 'kruse', 'kjapp', 'duppe']
q012.0 ['goliat', 'elias_lunvik', 'kruse', 'traale', 'haakon', 'duppe', 'kjapp']
q077.0 ['vaaghals', 'helinor', 'klaeb', 'klure', 'grabben', 'kula']
q075.0 ['vaaghals', 'helinor', 'klaeb', 'klure']
q043 ['elias_city', 'storeblink', 'tralle']
q069.0 ['duppe']
q027.0 ['elias_city', 'stella', 'vannslanger']
q003.0 ['hurtigruten', 'storeblink', 'elias_lunvik', 'gaapaa', 'klaeb', 'klure']
q014.8 ['elias_lunvik', 'traale', 'jentebaat_brasil']
q029.5 ['klaeb', 'klure', 'stella', 'elias_city', 'racer', 'recer', 'berit', 'haakon']
q029.0 ['elias_city', 'stella', 'racer', 'recer', 'berit', 'bajas', 'kula', 'grabben', 'vaaghals', 'klaeb', 'klure']
q001.0 []
q014.0 ['gaapaa', 'elias_lunvik', 'stella', 'hurtigruten', 'haakon', 'duppe', 'kjapp', 'kruse', 'traale', 'jentebaater']
q014.2 ['stella', 'elias_lunvik', 'duppe', 'kjapp', 'traale', 'kruse', 'hurtigruten']
q014.4 ['hurtigruten', 'elias_lunvik', 'jentebaater', 'boyvind']
q092.4 ['vaaghals', 'elias_city']
q014.6 ['kruse', 'elias_lunvik', 'hurtigruten', 'traale']
q092.8 ['vaaghals', 'elias_city', 'duppe', 'kjapp', 'stella', 'gaapaa', 'kula', 'grabben', 'racer', 'recer', 'helinor']
q092.6 ['vaaghals', 'elias_city', 'duppe', 'kjapp', 'stella', 'gaapaa', 'kula', 'grabben', 'racer', 'recer', 'helinor']
q028.0 ['elias_city', 'stella', 'racer', 'recer', 'berit', 'bajas', 'klaeb', 'klure']
q030.0 ['klaeb', 'klure', 'hurtigruten', 'stella', 'vaaghals', 'kula', 'grabben']
q092.2 ['stella', 'kjapp', 'duppe', 'helinor', 'racer', 'berit', 'vaaghals', 'kula', 'grabben']
q060.0 ['elias_city', 'stella', 'vesle_boret', 'lille_grave']
q092.0 ['elias_city']
q094.0 ['klaeb', 'klure', 'krana', 'hurtigruten', 'racer', 'recer', 'stella', 'elias_lunvik', 'sjarke', 'berit', 'duppe', 'kjapp', 'kruse', 'gaapaa', 'jentebaater', 'kula', 'grabben', 'vaaghals', 'bajas', 'traale', 'helinor']
q038.0 ['elias_city', 'storeblink', 'tralle']
q047.0 ['storeblink', 'tralle', 'elias_city']
q062.0 ['elias_city', 'stella']
q022.0 ['elias_lunvik', 'hurtigruten', 'arbeidsbaater', 'kran_leif_juster', 'boyvind', 'gaffeltruck1', 'klure', 'kula', 'grabben', 'vaaghals', 'containerskip', 'spanskebaater']
q024.4 ['containerskip', 'jentebaater', 'elias_city']
q024.6 ['gaffeltruck1', 'elias_city']
q034.0 ['hurtigruten', 'elias_city', 'torre']
q024.2 ['elias_city', 'barnehagebaater', 'barnehagetante', 'cabincruiser']
q007.0 ['elias_lunvik', 'vaaghals']
q071.0 ['vaaghals', 'berit', 'racer', 'recer']
q024.8 ['elias_city', 'boyvind']
q070.0 ['elias_city', 'stella', 'kjapp', 'vesle_boret', 'lille_grave']
q081.0 ['kula', 'grabben', 'vaaghals', 'helinor']
q087.0 ['kula', 'grabben', 'vaaghals', 'helinor', 'racer', 'recer', 'gaapaa', 'traale', 'stella', 'kjapp', 'vesle_boret', 'lille_grave', 'duppe']
q009.0 ['elias_lunvik', 'vaaghals', 'kjapp', 'duppe', 'goliat']
q041.0 ['elias_city', 'helinor']
q026.0 ['elias_city', 'boyvind', 'stella', 'klaeb', 'klure']
q013.0 ['elias_lunvik', 'traale', 'kruse', 'duppe', 'kjapp', 'boyvind', 'jentebaater', 'hurtigruten', 'klure', 'klaeb', 'containerskip', 'marcus', 'martinus']
q051.0 ['elias_city', 'vaaghals', 'kula', 'torre', 'stella']
q032.0 ['elias_city', 'stella', 'klaeb', 'klure', 'boyvind']
q090.5 ['vaaghals', 'stella', 'kjapp', 'duppe', 'berit', 'racer']
q066.0 ['vaaghals', 'berit', 'racer', 'recer']
q090.0 ['elias_city']
q015.0 ['elias_lunvik', 'stella', 'berit', 'racer', 'recer', 'bajas', 'traale', 'duppe', 'kjapp']
q085.0 ['berit', 'racer', 'recer', 'gaapaa', 'helinor']
q067.0 ['elias_city', 'stella', 'kjapp', 'duppe']
q031.0 ['elias_city', 'stella']
q095.0 ['elias_lunvik', 'stella', 'storeblink', 'tralle']
q002.0 ['helinor', 'duppe', 'elias_lunvik', 'sjarke', 'traale', 'krana', 'klaeb', 'klure', 'kjapp', 'lilleblink', 'hurtigruten', 'storeblink']
q088.0 ['elias_city']
q089.0 ['kjapp', 'duppe', 'stella', 'racer', 'recer', 'berit', 'gaapaa']
q042.5 ['elias_city', 'helinor']
q072.0 ['elias_city', 'stella']
q042.0 ['elias_city', 'helinor', 'hurtigruten', 'traale']
q037.0 ['elias_city']
q083.0 ['kula', 'grabben', 'kjapp', 'stella', 'vaaghals']
q006.0 ['elias_lunvik', 'vaaghals']
q080.2 ['duppe']
q080.4 ['elias_city', 'stella', 'vesle_boret', 'lille_grave']
q073.0 ['duppe']
q008.0 ['elias_lunvik', 'vaaghals', 'kjapp', 'duppe', 'klure']
q086.0 ['elias_city', 'vesle_boret', 'lille_grave', 'kjapp', 'duppe']
q097.0 ['elias_lunvik', 'stella', 'storeblink', 'tralle', 'traale']
q040.0 ['storeblink', 'tralle', 'elias_city']
q035.0 ['elias_city', 'boyvind', 'containerskip']
q091.0 ['elias_city']
q091.5 ['stella', 'duppe', 'berit', 'racer']
q033.0 ['haakon', 'elias_city', 'stella']
q084.0 ['elias_city', 'vesle_boret', 'lille_grave', 'duppe']
q064.0 ['elias_city', 'stella', 'storeblink', 'tralle']
q082.0 ['elias_city', 'stella', 'kjapp', 'duppe', 'vesle_boret', 'lille_grave']
q068.0 ['elias_city', 'stella', 'kjapp', 'vesle_boret', 'lille_grave']
Sequence(code='q001.0', id=2835) []
[]
Sequence(code='q002.0', id=2836) ['duppe', 'elias_lunvik', 'helinor', 'hurtigruten', 'kjapp', 'klaeb', 'klure', 'krana', 'lilleblink', 'sjarke', 'storeblink', 'traale']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='helinor', id=6640), Asset(code='hurtigruten', id=6675), Asset(code='kjapp', id=6646), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='krana', id=6634), Asset(code='lilleblink', id=6643), Asset(code='sjarke', id=6645), Asset(code='storeblink', id=6632), Asset(code='traale', id=6637)]
Sequence(code='q003.0', id=2837) ['elias_lunvik', 'gaapaa', 'hurtigruten', 'klaeb', 'klure', 'storeblink']
[Asset(code='elias_lunvik', id=6685), Asset(code='gaapaa', id=6689), Asset(code='hurtigruten', id=6675), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='storeblink', id=6632)]
Sequence(code='q006.0', id=2899) ['elias_lunvik', 'vaaghals']
[Asset(code='elias_lunvik', id=6685), Asset(code='vaaghals', id=6676)]
Sequence(code='q007.0', id=2838) ['elias_lunvik', 'vaaghals']
[Asset(code='elias_lunvik', id=6685), Asset(code='vaaghals', id=6676)]
Sequence(code='q008.0', id=2839) ['duppe', 'elias_lunvik', 'kjapp', 'klure', 'vaaghals']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='kjapp', id=6646), Asset(code='klure', id=6649), Asset(code='vaaghals', id=6676)]
Sequence(code='q009.0', id=2840) ['duppe', 'elias_lunvik', 'goliat', 'kjapp', 'vaaghals']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='goliat', id=6647), Asset(code='kjapp', id=6646), Asset(code='vaaghals', id=6676)]
Sequence(code='q010.0', id=2841) ['duppe', 'elias_lunvik', 'kjapp', 'klaeb', 'klure', 'krabbe', 'krana', 'lilleblink']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='kjapp', id=6646), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='krabbe', id=6725), Asset(code='krana', id=6634), Asset(code='lilleblink', id=6643)]
Sequence(code='q012.0', id=2849) ['duppe', 'elias_lunvik', 'goliat', 'haakon', 'kjapp', 'kruse', 'traale']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='goliat', id=6647), Asset(code='haakon', id=6690), Asset(code='kjapp', id=6646), Asset(code='kruse', id=6644), Asset(code='traale', id=6637)]
Sequence(code='q012.5', id=2850) ['duppe', 'elias_lunvik', 'kjapp', 'kruse', 'traale']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='kjapp', id=6646), Asset(code='kruse', id=6644), Asset(code='traale', id=6637)]
Sequence(code='q013.0', id=2851) ['boyvind', 'containerskip', 'duppe', 'elias_lunvik', 'hurtigruten', 'jentebaater', 'kjapp', 'klaeb', 'klure', 'kruse', 'marcus', 'martinus', 'traale']
[Asset(code='boyvind', id=6678), Asset(code='containerskip', id=6681), Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='hurtigruten', id=6675), Asset(code='jentebaater', id=7115), Asset(code='kjapp', id=6646), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='kruse', id=6644), Asset(code='marcus', id=7135), Asset(code='martinus', id=7136), Asset(code='traale', id=6637)]
Sequence(code='q014.0', id=2852) ['duppe', 'elias_lunvik', 'gaapaa', 'haakon', 'hurtigruten', 'jentebaater', 'kjapp', 'kruse', 'stella', 'traale']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='gaapaa', id=6689), Asset(code='haakon', id=6690), Asset(code='hurtigruten', id=6675), Asset(code='jentebaater', id=7115), Asset(code='kjapp', id=6646), Asset(code='kruse', id=6644), Asset(code='stella', id=6672), Asset(code='traale', id=6637)]
Sequence(code='q014.2', id=2853) ['duppe', 'elias_lunvik', 'hurtigruten', 'kjapp', 'kruse', 'stella', 'traale']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='hurtigruten', id=6675), Asset(code='kjapp', id=6646), Asset(code='kruse', id=6644), Asset(code='stella', id=6672), Asset(code='traale', id=6637)]
Sequence(code='q014.4', id=2854) ['boyvind', 'elias_lunvik', 'hurtigruten', 'jentebaater']
[Asset(code='boyvind', id=6678), Asset(code='elias_lunvik', id=6685), Asset(code='hurtigruten', id=6675), Asset(code='jentebaater', id=7115)]
Sequence(code='q014.6', id=2855) ['elias_lunvik', 'hurtigruten', 'kruse', 'traale']
[Asset(code='elias_lunvik', id=6685), Asset(code='hurtigruten', id=6675), Asset(code='kruse', id=6644), Asset(code='traale', id=6637)]
Sequence(code='q014.8', id=2856) ['elias_lunvik', 'jentebaat_brasil', 'traale']
[Asset(code='elias_lunvik', id=6685), Asset(code='jentebaat_brasil', id=7062), Asset(code='traale', id=6637)]
Sequence(code='q015.0', id=2858) ['bajas', 'berit', 'duppe', 'elias_lunvik', 'kjapp', 'racer', 'recer', 'stella', 'traale']
[Asset(code='bajas', id=6677), Asset(code='berit', id=6679), Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='kjapp', id=6646), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672), Asset(code='traale', id=6637)]
MISSING q016.0 kµb
Sequence(code='q016.0', id=2907) ['bajas', 'berit', 'elias_lunvik', 'klure', 'k\xe6b', 'racer', 'recer', 'stella', 'traale']
[Asset(code='bajas', id=6677), Asset(code='berit', id=6679), Asset(code='elias_lunvik', id=6685), Asset(code='klure', id=6649), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672), Asset(code='traale', id=6637)]
Sequence(code='q016.8', id=2860) ['duppe', 'elias_lunvik', 'kjapp', 'klaeb', 'klure']
[Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='kjapp', id=6646), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649)]
Sequence(code='q021.0', id=2861) ['elias_lunvik', 'gaapaa', 'hurtigruten']
[Asset(code='elias_lunvik', id=6685), Asset(code='gaapaa', id=6689), Asset(code='hurtigruten', id=6675)]
Sequence(code='q022.0', id=2862) ['arbeidsbaater', 'boyvind', 'containerskip', 'elias_lunvik', 'gaffeltruck1', 'grabben', 'hurtigruten', 'klure', 'kran_leif_juster', 'kula', 'spanskebaater', 'vaaghals']
[Asset(code='arbeidsbaater', id=7114), Asset(code='boyvind', id=6678), Asset(code='containerskip', id=6681), Asset(code='elias_lunvik', id=6685), Asset(code='gaffeltruck1', id=6686), Asset(code='grabben', id=6688), Asset(code='hurtigruten', id=6675), Asset(code='klure', id=6649), Asset(code='kran_leif_juster', id=7006), Asset(code='kula', id=6693), Asset(code='spanskebaater', id=6701), Asset(code='vaaghals', id=6676)]
Sequence(code='q023.0', id=2863) ['boyvind', 'elias_city', 'hurtigruten']
[Asset(code='boyvind', id=6678), Asset(code='elias_city', id=6684), Asset(code='hurtigruten', id=6675)]
Sequence(code='q024.2', id=2864) ['barnehagebaater', 'barnehagetante', 'cabincruiser', 'elias_city']
[Asset(code='barnehagebaater', id=7113), Asset(code='barnehagetante', id=7011), Asset(code='cabincruiser', id=6680), Asset(code='elias_city', id=6684)]
Sequence(code='q024.4', id=2865) ['containerskip', 'elias_city', 'jentebaater']
[Asset(code='containerskip', id=6681), Asset(code='elias_city', id=6684), Asset(code='jentebaater', id=7115)]
Sequence(code='q024.6', id=2866) ['elias_city', 'gaffeltruck1']
[Asset(code='elias_city', id=6684), Asset(code='gaffeltruck1', id=6686)]
Sequence(code='q024.8', id=2867) ['boyvind', 'elias_city']
[Asset(code='boyvind', id=6678), Asset(code='elias_city', id=6684)]
Sequence(code='q025.0', id=2870) ['arbeidsbaater', 'cabincruiser', 'elias_city', 'fiskebaat', 'kran_leif_juster', 'spanskebaater', 'torre']
[Asset(code='arbeidsbaater', id=7114), Asset(code='cabincruiser', id=6680), Asset(code='elias_city', id=6684), Asset(code='fiskebaat', id=7008), Asset(code='kran_leif_juster', id=7006), Asset(code='spanskebaater', id=6701), Asset(code='torre', id=6703)]
Sequence(code='q026.0', id=2868) ['boyvind', 'elias_city', 'klaeb', 'klure', 'stella']
[Asset(code='boyvind', id=6678), Asset(code='elias_city', id=6684), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='stella', id=6672)]
MISSING q027.0 vannslanger
Sequence(code='q027.0', id=2869) ['elias_city', 'stella', 'vannslanger']
[Asset(code='elias_city', id=6684), Asset(code='stella', id=6672)]
Sequence(code='q028.0', id=2913) ['bajas', 'berit', 'elias_city', 'klaeb', 'klure', 'racer', 'recer', 'stella']
[Asset(code='bajas', id=6677), Asset(code='berit', id=6679), Asset(code='elias_city', id=6684), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672)]
Sequence(code='q029.0', id=2908) ['bajas', 'berit', 'elias_city', 'grabben', 'klaeb', 'klure', 'kula', 'racer', 'recer', 'stella', 'vaaghals']
[Asset(code='bajas', id=6677), Asset(code='berit', id=6679), Asset(code='elias_city', id=6684), Asset(code='grabben', id=6688), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='kula', id=6693), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672), Asset(code='vaaghals', id=6676)]
Sequence(code='q029.5', id=2914) ['berit', 'elias_city', 'haakon', 'klaeb', 'klure', 'racer', 'recer', 'stella']
[Asset(code='berit', id=6679), Asset(code='elias_city', id=6684), Asset(code='haakon', id=6690), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672)]
Sequence(code='q030.0', id=2871) ['grabben', 'hurtigruten', 'klaeb', 'klure', 'kula', 'stella', 'vaaghals']
[Asset(code='grabben', id=6688), Asset(code='hurtigruten', id=6675), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='kula', id=6693), Asset(code='stella', id=6672), Asset(code='vaaghals', id=6676)]
Sequence(code='q031.0', id=2872) ['elias_city', 'stella']
[Asset(code='elias_city', id=6684), Asset(code='stella', id=6672)]
Sequence(code='q032.0', id=2910) ['boyvind', 'elias_city', 'klaeb', 'klure', 'stella']
[Asset(code='boyvind', id=6678), Asset(code='elias_city', id=6684), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='stella', id=6672)]
Sequence(code='q033.0', id=2915) ['elias_city', 'haakon', 'stella']
[Asset(code='elias_city', id=6684), Asset(code='haakon', id=6690), Asset(code='stella', id=6672)]
Sequence(code='q034.0', id=2873) ['elias_city', 'hurtigruten', 'torre']
[Asset(code='elias_city', id=6684), Asset(code='hurtigruten', id=6675), Asset(code='torre', id=6703)]
Sequence(code='q037.0', id=2843) ['elias_city']
[Asset(code='elias_city', id=6684)]
Sequence(code='q038.0', id=2844) ['elias_city', 'storeblink', 'tralle']
[Asset(code='elias_city', id=6684), Asset(code='storeblink', id=6632), Asset(code='tralle', id=6641)]
Sequence(code='q039.0', id=2845) ['duppe', 'elias_city', 'gaapaa', 'kjapp', 'krana', 'lilleblink', 'sjarke']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='gaapaa', id=6689), Asset(code='kjapp', id=6646), Asset(code='krana', id=6634), Asset(code='lilleblink', id=6643), Asset(code='sjarke', id=6645)]
Sequence(code='q040.0', id=2846) ['elias_city', 'storeblink', 'tralle']
[Asset(code='elias_city', id=6684), Asset(code='storeblink', id=6632), Asset(code='tralle', id=6641)]
Sequence(code='q041.0', id=2847) ['elias_city', 'helinor']
[Asset(code='elias_city', id=6684), Asset(code='helinor', id=6640)]
Sequence(code='q042.0', id=2848) ['elias_city', 'helinor', 'hurtigruten', 'traale']
[Asset(code='elias_city', id=6684), Asset(code='helinor', id=6640), Asset(code='hurtigruten', id=6675), Asset(code='traale', id=6637)]
Sequence(code='q042.5', id=2916) ['elias_city', 'helinor']
[Asset(code='elias_city', id=6684), Asset(code='helinor', id=6640)]
Sequence(code='q043', id=2973) ['elias_city', 'storeblink', 'tralle']
[Asset(code='elias_city', id=6684), Asset(code='storeblink', id=6632), Asset(code='tralle', id=6641)]
Sequence(code='q047.0', id=2875) ['elias_city', 'storeblink', 'tralle']
[Asset(code='elias_city', id=6684), Asset(code='storeblink', id=6632), Asset(code='tralle', id=6641)]
Sequence(code='q048.0', id=2900) ['elias_city', 'vaaghals']
[Asset(code='elias_city', id=6684), Asset(code='vaaghals', id=6676)]
Sequence(code='q048.2', id=2901) ['elias_city', 'lille_grave', 'vaaghals', 'vesle_boret']
[Asset(code='elias_city', id=6684), Asset(code='lille_grave', id=6695), Asset(code='vaaghals', id=6676), Asset(code='vesle_boret', id=6704)]
Sequence(code='q048.4', id=2902) ['elias_city', 'vaaghals']
[Asset(code='elias_city', id=6684), Asset(code='vaaghals', id=6676)]
Sequence(code='q050.0', id=2917) ['elias_city', 'grabben', 'kula', 'torre', 'vaaghals']
[Asset(code='elias_city', id=6684), Asset(code='grabben', id=6688), Asset(code='kula', id=6693), Asset(code='torre', id=6703), Asset(code='vaaghals', id=6676)]
Sequence(code='q051.0', id=2918) ['elias_city', 'kula', 'stella', 'torre', 'vaaghals']
[Asset(code='elias_city', id=6684), Asset(code='kula', id=6693), Asset(code='stella', id=6672), Asset(code='torre', id=6703), Asset(code='vaaghals', id=6676)]
Sequence(code='q060.0', id=2878) ['elias_city', 'lille_grave', 'stella', 'vesle_boret']
[Asset(code='elias_city', id=6684), Asset(code='lille_grave', id=6695), Asset(code='stella', id=6672), Asset(code='vesle_boret', id=6704)]
Sequence(code='q061.0', id=2876) ['elias_city', 'stella']
[Asset(code='elias_city', id=6684), Asset(code='stella', id=6672)]
Sequence(code='q062.0', id=2877) ['elias_city', 'stella']
[Asset(code='elias_city', id=6684), Asset(code='stella', id=6672)]
MISSING q063.0 hurtigrutea
Sequence(code='q063.0', id=2880) ['elias_city', 'hurtigrutea', 'klaeb', 'klure', 'stella']
[Asset(code='elias_city', id=6684), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='stella', id=6672)]
Sequence(code='q064.0', id=2879) ['elias_city', 'stella', 'storeblink', 'tralle']
[Asset(code='elias_city', id=6684), Asset(code='stella', id=6672), Asset(code='storeblink', id=6632), Asset(code='tralle', id=6641)]
Sequence(code='q065.0', id=2881) ['duppe', 'elias_city', 'kjapp', 'krana', 'lilleblink', 'sjarke', 'stella', 'traale']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='kjapp', id=6646), Asset(code='krana', id=6634), Asset(code='lilleblink', id=6643), Asset(code='sjarke', id=6645), Asset(code='stella', id=6672), Asset(code='traale', id=6637)]
Sequence(code='q066.0', id=2889) ['berit', 'racer', 'recer', 'vaaghals']
[Asset(code='berit', id=6679), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='vaaghals', id=6676)]
Sequence(code='q067.0', id=2890) ['duppe', 'elias_city', 'kjapp', 'stella']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='kjapp', id=6646), Asset(code='stella', id=6672)]
Sequence(code='q068.0', id=2891) ['elias_city', 'kjapp', 'lille_grave', 'stella', 'vesle_boret']
[Asset(code='elias_city', id=6684), Asset(code='kjapp', id=6646), Asset(code='lille_grave', id=6695), Asset(code='stella', id=6672), Asset(code='vesle_boret', id=6704)]
Sequence(code='q069.0', id=2892) ['duppe']
[Asset(code='duppe', id=6635)]
Sequence(code='q070.0', id=2909) ['elias_city', 'kjapp', 'lille_grave', 'stella', 'vesle_boret']
[Asset(code='elias_city', id=6684), Asset(code='kjapp', id=6646), Asset(code='lille_grave', id=6695), Asset(code='stella', id=6672), Asset(code='vesle_boret', id=6704)]
Sequence(code='q071.0', id=2893) ['berit', 'racer', 'recer', 'vaaghals']
[Asset(code='berit', id=6679), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='vaaghals', id=6676)]
Sequence(code='q072.0', id=2894) ['elias_city', 'stella']
[Asset(code='elias_city', id=6684), Asset(code='stella', id=6672)]
Sequence(code='q073.0', id=2895) ['duppe']
[Asset(code='duppe', id=6635)]
Sequence(code='q074.0', id=2896) ['duppe']
[Asset(code='duppe', id=6635)]
Sequence(code='q075.0', id=2897) ['helinor', 'klaeb', 'klure', 'vaaghals']
[Asset(code='helinor', id=6640), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='vaaghals', id=6676)]
Sequence(code='q076.0', id=2882) ['grabben', 'hurtigruten', 'kula']
[Asset(code='grabben', id=6688), Asset(code='hurtigruten', id=6675), Asset(code='kula', id=6693)]
Sequence(code='q077.0', id=2883) ['grabben', 'helinor', 'klaeb', 'klure', 'kula', 'vaaghals']
[Asset(code='grabben', id=6688), Asset(code='helinor', id=6640), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='kula', id=6693), Asset(code='vaaghals', id=6676)]
Sequence(code='q080.2', id=2887) ['duppe']
[Asset(code='duppe', id=6635)]
Sequence(code='q080.4', id=2888) ['elias_city', 'lille_grave', 'stella', 'vesle_boret']
[Asset(code='elias_city', id=6684), Asset(code='lille_grave', id=6695), Asset(code='stella', id=6672), Asset(code='vesle_boret', id=6704)]
Sequence(code='q081.0', id=2919) ['grabben', 'helinor', 'kula', 'vaaghals']
[Asset(code='grabben', id=6688), Asset(code='helinor', id=6640), Asset(code='kula', id=6693), Asset(code='vaaghals', id=6676)]
Sequence(code='q082.0', id=2920) ['duppe', 'elias_city', 'kjapp', 'lille_grave', 'stella', 'vesle_boret']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='kjapp', id=6646), Asset(code='lille_grave', id=6695), Asset(code='stella', id=6672), Asset(code='vesle_boret', id=6704)]
Sequence(code='q083.0', id=2921) ['grabben', 'kjapp', 'kula', 'stella', 'vaaghals']
[Asset(code='grabben', id=6688), Asset(code='kjapp', id=6646), Asset(code='kula', id=6693), Asset(code='stella', id=6672), Asset(code='vaaghals', id=6676)]
Sequence(code='q084.0', id=2936) ['duppe', 'elias_city', 'lille_grave', 'vesle_boret']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='lille_grave', id=6695), Asset(code='vesle_boret', id=6704)]
Sequence(code='q085.0', id=2922) ['berit', 'gaapaa', 'helinor', 'racer', 'recer']
[Asset(code='berit', id=6679), Asset(code='gaapaa', id=6689), Asset(code='helinor', id=6640), Asset(code='racer', id=6697), Asset(code='recer', id=6716)]
Sequence(code='q086.0', id=2923) ['duppe', 'elias_city', 'kjapp', 'lille_grave', 'vesle_boret']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='kjapp', id=6646), Asset(code='lille_grave', id=6695), Asset(code='vesle_boret', id=6704)]
Sequence(code='q087.0', id=2924) ['duppe', 'gaapaa', 'grabben', 'helinor', 'kjapp', 'kula', 'lille_grave', 'racer', 'recer', 'stella', 'traale', 'vaaghals', 'vesle_boret']
[Asset(code='duppe', id=6635), Asset(code='gaapaa', id=6689), Asset(code='grabben', id=6688), Asset(code='helinor', id=6640), Asset(code='kjapp', id=6646), Asset(code='kula', id=6693), Asset(code='lille_grave', id=6695), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672), Asset(code='traale', id=6637), Asset(code='vaaghals', id=6676), Asset(code='vesle_boret', id=6704)]
Sequence(code='q088.0', id=2925) ['elias_city']
[Asset(code='elias_city', id=6684)]
Sequence(code='q089.0', id=2935) ['berit', 'duppe', 'gaapaa', 'kjapp', 'racer', 'recer', 'stella']
[Asset(code='berit', id=6679), Asset(code='duppe', id=6635), Asset(code='gaapaa', id=6689), Asset(code='kjapp', id=6646), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672)]
Sequence(code='q090.0', id=2926) ['elias_city']
[Asset(code='elias_city', id=6684)]
Sequence(code='q090.5', id=2927) ['berit', 'duppe', 'kjapp', 'racer', 'stella', 'vaaghals']
[Asset(code='berit', id=6679), Asset(code='duppe', id=6635), Asset(code='kjapp', id=6646), Asset(code='racer', id=6697), Asset(code='stella', id=6672), Asset(code='vaaghals', id=6676)]
Sequence(code='q091.0', id=2928) ['elias_city']
[Asset(code='elias_city', id=6684)]
Sequence(code='q091.5', id=2929) ['berit', 'duppe', 'racer', 'stella']
[Asset(code='berit', id=6679), Asset(code='duppe', id=6635), Asset(code='racer', id=6697), Asset(code='stella', id=6672)]
Sequence(code='q092.0', id=2930) ['elias_city']
[Asset(code='elias_city', id=6684)]
Sequence(code='q092.2', id=2931) ['berit', 'duppe', 'grabben', 'helinor', 'kjapp', 'kula', 'racer', 'stella', 'vaaghals']
[Asset(code='berit', id=6679), Asset(code='duppe', id=6635), Asset(code='grabben', id=6688), Asset(code='helinor', id=6640), Asset(code='kjapp', id=6646), Asset(code='kula', id=6693), Asset(code='racer', id=6697), Asset(code='stella', id=6672), Asset(code='vaaghals', id=6676)]
Sequence(code='q092.4', id=2932) ['elias_city', 'vaaghals']
[Asset(code='elias_city', id=6684), Asset(code='vaaghals', id=6676)]
Sequence(code='q092.6', id=2933) ['duppe', 'elias_city', 'gaapaa', 'grabben', 'helinor', 'kjapp', 'kula', 'racer', 'recer', 'stella', 'vaaghals']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='gaapaa', id=6689), Asset(code='grabben', id=6688), Asset(code='helinor', id=6640), Asset(code='kjapp', id=6646), Asset(code='kula', id=6693), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672), Asset(code='vaaghals', id=6676)]
Sequence(code='q092.8', id=2934) ['duppe', 'elias_city', 'gaapaa', 'grabben', 'helinor', 'kjapp', 'kula', 'racer', 'recer', 'stella', 'vaaghals']
[Asset(code='duppe', id=6635), Asset(code='elias_city', id=6684), Asset(code='gaapaa', id=6689), Asset(code='grabben', id=6688), Asset(code='helinor', id=6640), Asset(code='kjapp', id=6646), Asset(code='kula', id=6693), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='stella', id=6672), Asset(code='vaaghals', id=6676)]
Sequence(code='q094.0', id=2903) ['bajas', 'berit', 'duppe', 'elias_lunvik', 'gaapaa', 'grabben', 'helinor', 'hurtigruten', 'jentebaater', 'kjapp', 'klaeb', 'klure', 'krana', 'kruse', 'kula', 'racer', 'recer', 'sjarke', 'stella', 'traale', 'vaaghals']
[Asset(code='bajas', id=6677), Asset(code='berit', id=6679), Asset(code='duppe', id=6635), Asset(code='elias_lunvik', id=6685), Asset(code='gaapaa', id=6689), Asset(code='grabben', id=6688), Asset(code='helinor', id=6640), Asset(code='hurtigruten', id=6675), Asset(code='jentebaater', id=7115), Asset(code='kjapp', id=6646), Asset(code='klaeb', id=6650), Asset(code='klure', id=6649), Asset(code='krana', id=6634), Asset(code='kruse', id=6644), Asset(code='kula', id=6693), Asset(code='racer', id=6697), Asset(code='recer', id=6716), Asset(code='sjarke', id=6645), Asset(code='stella', id=6672), Asset(code='traale', id=6637), Asset(code='vaaghals', id=6676)]
Sequence(code='q095.0', id=2904) ['elias_lunvik', 'stella', 'storeblink', 'tralle']
[Asset(code='elias_lunvik', id=6685), Asset(code='stella', id=6672), Asset(code='storeblink', id=6632), Asset(code='tralle', id=6641)]
Sequence(code='q097.0', id=2905) ['elias_lunvik', 'stella', 'storeblink', 'traale', 'tralle']
[Asset(code='elias_lunvik', id=6685), Asset(code='stella', id=6672), Asset(code='storeblink', id=6632), Asset(code='traale', id=6637), Asset(code='tralle', id=6641)]

WARNING: Unknown assets in list:
q016.0: kµb
q027.0: vannslanger
q063.0: hurtigrutea

"""