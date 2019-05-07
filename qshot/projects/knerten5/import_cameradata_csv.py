# -*- coding: utf-8-*-

from __future__ import division
import csv as _csv
import json
import datetime as dt
_csv.register_dialect('shitfuck', delimiter='\t')

from qshot import Path, api

MEAT = {
    'Camera Clip Name':           ('str',      'clip_name'),
    'Camera Model':               ('str',      'camera'),
    'Custom LUT File Name':       ('str',      'lut'),
    'Exposure Index ASA':         ('int',      'iso'),
    'Exposure Time':              ('int',      'exposure'),
    'Lens Focal Length':          ('int',      'focal_length'),
    'Lens Focus Distance':        ('float',    'focus_distance'),
    'Lens Model':                 ('str',      'lens'),
    'Shutter Angle':              ('float',    'shutter_angle'),
    'System Image Creation Date': ('str',      'date'),
    'System Image Creation Time': ('str',      'time')
    }

def unicode_csv_reader(utf8_data, inject_linenumber=False, **kwargs):
	"""http://stackoverflow.com/questions/904041/reading-a-utf8-csv-file-with-python"""
	CSV = Path(utf8_data)
	read = CSV.lines()
	headers = [x for x in read[0].split('\t')]
	lines = [x.split('\t') for x in read[1]]

	with open(utf8_data, 'rU') as FILE:
		csv_reader = _csv.reader((line.replace('\0','') for line in FILE), delimiter='\t')

		raw_data = [row for row in csv_reader]
		headers = raw_data[0]
		rows = []
		for i, row in enumerate(raw_data[1:]):
			cells = [cell for cell in row]
			dct = dict(zip(headers, cells))
			rows.append(dct)

		return rows

def map_data(data):
	data2 = {}
	for name, (datatype, code) in MEAT.items():
		if not data.get(name) and datatype in ('int', 'float'):
			data2[code] = 0
		else:
			value = data.get(name, '')
			if datatype=='float':
				data2[code] = float(value or '0')
			elif datatype=='int':
				data2[code] = int(float(value or '0'))
			else:
				data2[code] = value
	return data2

if __name__=='__main__':
	MISSING = {}

	shotdata = api.find('Shot', project_id=1006)
	SHOTS = {}

	for s in shotdata:
		SHOTS.setdefault(s.location, [])
		SHOTS[s.location].append(s)

	files = Path(r'N:\knerten5\transfer\toQ\storyline\PKG - kamerametadata_knerten05\meatadata_knerten').files('*.csv')
	count = 0
	for i, p in enumerate(files):
		now = '%s - ' % dt.datetime.now()
		csvtakes_raw = unicode_csv_reader(p, inject_linenumber=True)
		data = dict((k,v.strip()) for k,v in csvtakes_raw[0].items()
		            if v not in  ('', '--') and k in MEAT.keys())
		data['Exposure Time'] = data['Exposure Time'].split('.')[0]

		shots = SHOTS.get(data['Camera Clip Name'])
		if not shots:
			continue

		print(now+'Do %i of %i csvs: %s' % (i+1, len(files), p.name))

		data2 = map_data(data)
		for shot in shots:
			if shot.sm_notes:
				continue
			for k in ('lens', 'camera', 'iso', 'focal_length', 'focus_distance'):
				shot.setattr(k, data2[k])
			shot.sm_notes = json.dumps(data2)

			count+=1
			if count % 100 == 0 and count != 0:
				print(now+'Commit to database')
				shot.commit()
	print(now+'Commit to database')
	shot.commit()
	print(now+'Done')
