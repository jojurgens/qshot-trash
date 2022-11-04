# -*- coding: utf-8-*-

from __future__ import division, print_function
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
    'System Image Creation Date': ('str',      'shoot_date'),
    'System Image Creation Time': ('str',      'time'),
    'Image Height':               ('int',      'height'),
    'Image Width':                ('int',      'width'),
    }
MEAT_DIR = r'N:\knerten5\transfer\toQ\storyline\PKG - kamerametadata_knerten05\meatadata_knerten'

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
	shotdata = api._fnd('Shot', project_id=1006)
	##                    id=[42569, 42642, 42575, 42574, 42573, 42572, 42571, 42613, 42612, 42615, 42614, 42577, 42582, 42567, 42560, 42559, 42637, 42558, 42632, 42631, 42630, 42561, 42570, 42581, 42580, 42579, 42578, 42576, 42568])
	shotdata.fetch_custom_columns()
	all_shots = {}
	count = 0

	for s in shotdata:
		#if not s.lens:
		all_shots.setdefault(s.location, [])
		all_shots[s.location].append(s)

	for i, (take, shots) in enumerate(all_shots.items()):
		##if take!='A042C030_180921_R0QR':
		##	continue
		p = Path(MEAT_DIR, take+'.mov.csv')
		if not p.exists():
			p = Path(MEAT_DIR, take+'.csv')
			if not p.exists():
				print('MISSING: '+take)
				continue
		#print(p)

		csvtakes_raw = unicode_csv_reader(p, inject_linenumber=True)
		data = dict((k,v.strip()) for k,v in csvtakes_raw[0].items()
		            if v not in  ('', '--') and k in MEAT.keys())
		data['Exposure Time'] = data['Exposure Time'].split('.')[0]

		#print('\n%s - Do %i of %i takes: %s' % (dt.datetime.now(), i+1, len(shots), p.name))

		data2 = map_data(data)
		for shot in shots:
			#if shot.sm_notes:
			#	continue
			for k in  ('width', 'height', 'shoot_date',
			           'lens', 'camera', 'iso', 'focal_length', 'focus_distance'):
				if shot[k] != data2[k]:
					print('    %s = %s' % (k, data2[k]))
					shot.setattr(k, data2[k])
			shot.sm_notes = json.dumps(data2)

			count+=1
			if count % 100 == 0 and count != 0:
				print('%s - Commit to database' % dt.datetime.now())
				shot.commit()
	print('%s - Commit to database' % dt.datetime.now())
	shot.commit()
	print('%s - Done' % dt.datetime.now())