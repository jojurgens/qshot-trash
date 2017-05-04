# -*- coding: utf-8-*-
from __future__ import division
import time
import csv as _csv
_csv.register_dialect('google_pasted', delimiter='\t', quotechar='"')
_csv.register_dialect('google_csv', delimiter=',', quotechar='"')

from qshot import Path

def _api_shots():
	import qshot.api as api
	api.find('Project', code='knerten4')
	tm = time.time()
	shotlist = api.find('Shot', projectname='knerten4')
	shotlist.execute()
	print 'get %i shots in %s sec - execute: %s, init: %s' % (len(shotlist), round(time.time()-tm, 3),
                                                              round(shotlist._timing['execute']['time_total'], 3),
                                                              round(shotlist._timing['init entities'], 3))
	return shotlist

def _api_takes():
	import qshot.api as api
	api.find('Project', code='knerten4')
	tm = time.time()
	takelist = api.find('Take', projectname='knerten4')
	takelist.execute()
	print 'get %i takes in %s sec - execute: %s, init: %s' % (len(takelist), round(time.time()-tm, 3),
                                                              round(takelist._timing['execute']['time_total'], 3),
                                                              round(takelist._timing['init entities'], 3))
	return takelist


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

# ------------------------------------------------------------------------------


def get_new_takes():
	def _unicode_csv_reader(utf8_data, dialect='google_pasted', inject_linenumber=False, **kwargs):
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


	# api: AIzaSyBmnSifLzFJ7QME_SRwhvwJdO1X8uDfQH8
	# pip install --upgrade google-api-python-client
	def _read_csv(csv_path, first_row=1, mapping=None):
		reader = _unicode_csv_reader(open(csv_path))

		rows = [x for x in reader]
		if first_row > 0:
			first_row -= 1
		headers = rows[first_row]
		data = [dict(zip(headers, row)) for row in rows[first_row+1:]]
		return data

	# --------------------------------------------------------------------------

	path = r'n:\knerten4\editorial\qshot_import\Knerten Polfarer-utf.ale'
	csvtakes_raw = _unicode_csv_reader(path, inject_linenumber=True)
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
	cache = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\projects\knerten4\kne223232233rten_takes.pcl')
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
	                     'takes':      [x[0].id for x in records],
	                     'sourcefile':  r'n:\knerten4\editorial\qshot_import\Knerten Polfarer-utf.ale'
	                     },
	                 'text': 'Create missing takes from ALE (2016-11-04) (wtf)',
	                 'project_id': 1002}

	import qshot.api.activity as api_activity
	act = api_activity.create(activity_data, commit=True)
	return records


def rename_takes_shots():
	# Moved from map_takes_to_shots

	def _rename_shots(shotlist):
		for x in shotlist:
			t = x.title
			if t and 'ROALD' not in t:
				tits =  t[:8][:4] + t[:8][4:]
				print '_rename_shots" %s/%s: %s' % (x.code, x.id, tits)
				x.setattr('title', tits)
		x.commit()

	def _rename_takes(takelist):
		for x in takelist:
			t = x.code
			if t and 'ROALD' not in t:
				tits =  t[:4] + t[-4:]
				print '_rename_takes: %s/%s: %s' % (x.code, x.id, tits)
				x.setattr('name', tits)
		x.commit()

	def _set_take_thumbnails():
		from qshot.sql.model import Take
		takes = Take.find(Take.projectname=='knerten4',
		                  joinedload=['files'])
		for t in takes:
			if len(t.files)>1:
				files = sorted([(f.thumbnail['thumbnail_source_dimensions'][0], f)
				                for f in t.files])
				if files[0][1]._thumbnail:
					t._thumbnail = files[0][1]._thumbnail
			elif t.files and files[0][1]._thumbnail:
				t._thumbnail = t.files[-1]._thumbnail
		Take.commit()

	# --------------------------------------------------------------------------

	shotlist = _api_shots()
	takelist = _api_takes()
	_rename_shots(shotlist)
	_rename_takes(takelist)
	_set_take_thumbnails()

def setattr(entity, key, value):
	new_value = t2f(value, 25)
	if value != new_value:
		print '%s/%s: %s > %s' % (entity.code, entity.id, value, new_value)
		entity.setattr(key, new_value)

def fix_cocksucker_framenumbers():
	import qshot.api as api
	from qshot.lib.edl import t2f

	takes = api.find('Take', projectname='knerten4')
	for t in takes:
		setattr(t, 'cut_in',  t.cut_in_tc)
		setattr(t, 'cut_out', t.cut_out_tc)
		length = t.cut_out - t.cut_in + 1
		setattr(t, 'length_real',  length)
		setattr(t, 'length_xsheet', length)

	t.commit( batch_update_activity={'group':'knerten4_takes_ALE_import',
		                             'text': 'Fix 24/25 fps on takes',
	                                 'projetname': 'knerten4',
		                             'project_id': 1002},
		      commit_for_real = True)

def map_takes_to_shots():
	def by_cut(entlist):
		boogers = {}
		for x in entlist:
			key = int(x.cut_in), int(x.cut_out)
			if key in boogers:
				print 'OVERLAP', x.entity_type, key, x
			else:
				boogers[key] = x
		return boogers

	# --------------------------------------------------------------------------

	shotlist = _api_shots()
	takelist = _api_takes()
	shots_by_cut = by_cut(shotlist)
	takes_by_cut = by_cut(takelist)

	matches = dict((k,{}) for k in ('vfx_match', 'vfx_orphan',
	                                'nofx_match', 'nofx_orphan'))

	for x in shotlist:
		x.__dict__['_TAKES'] = []
	for x in takelist:
		x.__dict__['_SHOTS'] = []

	for (shot_in, shot_out), shot in shots_by_cut.items():
		for (take_in, take_out), take in takes_by_cut.items():
			if take_in <= shot_in and take_out >= shot_out\
			   and take.name == shot.title:
				#print 'FUICKMATCH', shot.code, take.code, (shot_in, shot_out), (take_in, take_out)
				shot._TAKES.append(take)
				take._SHOTS.append(shot)

	for s in shotlist:
		#if s._TAKES and 'vfx' in s.tagstr.lower():
		#	print 'match', len(s._TAKES), s.code, s.tagstr
		if s._TAKES:
			if 'vfx' in s.tagstr.lower():
				matches['vfx_match'][s.code] = s
			else:
				matches['nofx_match'][s.code] = s
		else:
			if 'vfx' in s.tagstr.lower():
				matches['vfx_orphan'][s.code] = s
			else:
				matches['nofx_orphan'][s.code] = s

	for k in ('vfx_match', 'vfx_orphan', 'nofx_match', 'nofx_orphan'):
		print k, len(matches[k])


	from qshot.sql.model import Shot,Take
	db_shots = Shot.find(Shot.projectname=='knerten4')
	db_takes = Take.find(Take.projectname=='knerten4')
	db_shots = dict((x.id,x) for x in db_shots)
	db_takes = dict((x.id,x) for x in db_takes)
	db_takes

	for s in shotlist:
		if s._TAKES:
			if len(s._TAKES) > 1:
				print len(s._TAKES), 'on', s, s._TAKES
				print '  ',s._TAKES[0].cut_in, s._TAKES[0].cut_out
				print '  ',s._TAKES[1].cut_in, s._TAKES[1].cut_out
			dbshot = db_shots[s.id]
			db_shottakes = [db_takes[t.id] for t in s._TAKES]
			print s.id, [t.id for t in s._TAKES], dbshot, db_shottakes

			# Update shot record
			dbshot.takes = db_shottakes
			if len(db_shottakes) == 1:
				t = db_shottakes[0]
				#lens = t.lens
				#if lens.endswith('mm'):
				#	tokens = lens.split(' ')
				#	lens = '%s (%s)' % (tokens[-1], ' '.join(tokens[:-1]))
				dbshot.sm_rig    = t.code
				dbshot.sm_camera = t.camera
				dbshot.sm_moco   = t.lens.split(' ')[-1]
				dbshot.sm_notes  = t.comment
				dbshot.sm_passes = t.description
				dbshot.sm_mattepaint = t.tagstr.replace('#',', ')
				dbshot.vfx_mattepainting = True
			else:
				if db_shottakes:
					dbshot.sm_rig = ','.join([x.code for x in db_shottakes])
					dbshot.sm_notes  = 'More than one matching take found'
				else:
					dbshot.sm_notes  = 'No matching takes found'

	Shot.commit()


"""
NOT CREATED ON FIRST RUN?
+----------------------+---------+-------------+-------------+------------+----------+--------------------------------------------------------------------------------------------------------------+-------------+-----------------------+----------------------+--------+-------------+-------------+
| code                 | seqname | sequence_id | projectname | project_id | shotname | comment                                                                                                      | description | tagstr                | lens                 | status | cut_in_tc   | cut_out_tc  |
+----------------------+---------+-------------+-------------+------------+----------+--------------------------------------------------------------------------------------------------------------+-------------+-----------------------+----------------------+--------+-------------+-------------+
| A068C018_160409_R10R | 24B     |        2982 | knerten4    |       1002 | 400      |                                                                                                              |             | circled#ale_2017      | Leica Summicron 75mm | rej    | 10:58:58:19 | 11:00:03:21 |
| A024C001_160310_R10R | 16      |        2982 | knerten4    |       1002 | 154a     | A: hh HTOT fra bak far mot lass - Far K.H. for lillebror - K.V. i slutt B: TOT  scenen til og med Mor kommer |             | circled#ale_2017      | Leica Summicron 75mm | rej    | 13:42:10:19 | 13:43:42:03 |
| A024C002_160310_R10R | 16      |        2982 | knerten4    |       1002 | 154a     | A: hh HTOT fra bak far mot lass - Far K.H. for lillebror - K.V. i slutt B: TOT  scenen til og med Mor kommer |             | best#circled#ale_2017 | Leica Summicron 75mm | rej    | 13:46:10:13 | 13:49:22:12 |
| A070C009_160409_R10R | 24B     |        2982 | knerten4    |       1002 | 408      |                                                                                                              |             | circled#ale_2017      | Leica Summicron 35mm | rej    | 15:48:19:23 | 15:49:16:24 |
+----------------------+---------+-------------+-------------+------------+----------+--------------------------------------------------------------------------------------------------------------+-------------+-----------------------+----------------------+--------+-------------+-------------+
"""

# Create new take from ALE
if __name__=='__main__':
	#takes = get_new_takes()
	#create_new_takes(takes)
	rename_takes_shots()
	fix_cocksucker_framenumbers()
	map_takes_to_shots()