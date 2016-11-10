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

	# ASSETS
	seq_assets = {}
	for key, entry in seqs.items():
		assetnames = [x.strip() for x in entry['Characters'].split(',') if x.strip()]
		seq_assets[key] = sorted(set(assetnames))


	from qshot.sql.model import Sequence, Asset
	dbseqs = Sequence.find(Sequence.projectname=='elias')
	dbassets = Asset.find(Asset.projectname=='elias', Asset.type=='char')
	dbassets = dict((x.code,x) for x in dbassets)

	for dbseq in dbseqs:
		merge_value = dbseq[merge_column[1]]
		asset_records = []#seq_assets[merge_value]
		if merge_value in seq_assets:
			for assname in seq_assets[merge_value]:
				if assname in dbassets:
					asset_records.append(dbassets[assname])
			print dbseq, seq_assets[merge_value]
			print asset_records
			dbseq.assets = asset_records
	Asset.commit()
##	for dbseq in dbseqs:
##		merge_value = dbseq[merge_column[1]]
##		if merge_value in seqs:
##			import_entry = seqs[merge_value]
##			for qs_key in ('time_of_day','mood','water','title'):
##				csv_key = map_qs_to_csv[qs_key]
##				if qs_key in Sequence.columns():
##					csv_value = import_entry[csv_key]
##					print import_entry[merge_column[0]], dbseq, qs_key, csv_value
##					dbseq[qs_key] = csv_value
##	Sequence.commit()