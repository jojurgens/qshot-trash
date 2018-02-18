# -*- coding: utf-8-*-

from __future__ import division
import csv
csv.register_dialect('google_pasted', delimiter='\t', quotechar='"')
csv.register_dialect('google_csv', delimiter=',', quotechar='"')


import qshot
from qshot import Path

def unicode_csv_reader(utf8_data, dialect='google_csv', **kwargs):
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


if __name__=='__main__':
	csvpath = r'C:\qvisten_pipeline\qshot-dev\qshot\apps\csv_import\Kutoppen - Sequence overview - 4Jo.csv'
	data = unicode_csv_reader(csvpath)
	seqs_csvdata = {}
	for entry in data:
		for k in ('Location','Chars','Props'):
			value = entry[k]
			value = value.replace('\r','').replace('\n','')
			value = value.replace(' ','')
			if value:
				print value.split(',')
				entry[k] = value.split(',')
			else:
				entry[k] = []
		assets = sorted([x for x in (entry['Location'] + entry['Chars'] + entry['Props']) if x])
		seqs_csvdata[entry['Qshot Seq']] = {'code': entry['Qshot Seq'],
		                                    'priority': entry['Prod Order'],
		                                    'db_assets': assets}


	from qshot.sql.model import Sequence, Asset
	db_assets = Asset.find(Asset.projectname=='kutoppen')
	db_seqs = Sequence.find(Sequence.projectname=='kutoppen')
	db_assets = dict((x.code,x) for x in db_assets)
	db_seqs = dict((x.code,x) for x in db_seqs)

	for seqname in sorted(seqs_csvdata):
		if seqname not in db_seqs:
			print 'UNKNOWN SEQ', seqname
			continue

		seq_csv_entry = seqs_csvdata[seqname]
		if seq_csv_entry['priority']:
			db_seqs[seqname].production_order = seq_csv_entry['priority']
		else:
			db_seqs[seqname].production_order = 0

##		if seq_csv_entry['db_assets']:
##			for assname in seq_csv_entry['db_assets']:
##				if assname not in db_assets:
##					print 'UNKNOWN ASSET', seqname, assname
##				else:
##					seq_assets.append(db_assets[assname])
##		print db_seqs[seqname], seq_assets
##		db_seqs[seqname].assets = seq_assets
	Sequence.commit()
##	for seqname in sorted(seqs_csvdata):
##		if seqname not in db_seqs:
##			print 'UNKNOWN SEQ', seqname
##			continue
##		seq_assets = []
##		seq_csv_entry = seqs_csvdata[seqname]
##		if seq_csv_entry['db_assets']:
##			for assname in seq_csv_entry['db_assets']:
##				if assname not in db_assets:
##					print 'UNKNOWN ASSET', seqname, assname
##				else:
##					seq_assets.append(db_assets[assname])
##		print db_seqs[seqname], seq_assets
##		db_seqs[seqname].assets = seq_assets
##	Sequence.commit()