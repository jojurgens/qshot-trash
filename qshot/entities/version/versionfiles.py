from __future__ import print_function
# ------------------------------------------------------------------------------
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
	if os.path.basename(x)=='':
		raise Exception('cant find qshot directory')
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

"""
(u'q010.0_s001.5', '547 days', u'q010.0_s001.5_comp_v001'),
(u'q020.0_s008.0', '11 minutes', u'q020.0_s008.0_comp_v001'),
        (u'q027.0_s019.0', '38 minutes', u'q027.0_s019.0_comp_v001'),
        (u'q027.0_s022.0', '18 minutes', u'q027.0_s022.0_comp_v001'),
        (u'q040.0_s006.0', '2 minutes', u'q040.0_s006'),


"""

SHAT = [(u'q004.0_s031.0', '43 days', u'q004.0_s031.0_comp_v001'),
        (u'q009.0_s001.0', '1 minutes', u'q009.0_s001.0_comp_v001'),
        (u'q009.0_s007.0', '210 days', u'q009.0_s007'),
        (u'q009.0_s008.0', '139 days', u'q009.0_s008.0_comp_v001'),
        (u'q009.0_s028.0', '6 minutes', u'q009.0_s028'),
        (u'q010.0_s001.6', '543 days', u'q010.0_s001.6_comp_v001'),
        (u'q011.0_s005.0', '2 minutes', u'q011.0_s005.0_comp_v001'),
        (u'q011.0_s006.5', '2 minutes', u'q011.0_s006.5_comp_v001'),
        (u'q012.0_s010.0', '151 days', u'q012.0_s010.0_comp_v001'),
        (u'q013.0_s006.1', '1 hours', u'q013.0_s006.1_comp_v001'),
        (u'q017.0_s005.0', '1 hours', u'q017.0_s005.0_comp_v001'),
        (u'q022.0_s001.0', '3 minutes', u'q022.0_s001.0_comp_v001'),
        (u'q022.0_s005.0', '118 days', u'q022.0_s005.0_comp_v001'),
        (u'q027.0_s001.0', '2 minutes', u'q027.0_s001.0_comp_v001'),
        (u'q027.0_s008.5', '180 days', u'q027.0_s008.5_comp_v001'),
        (u'q027.0_s014.0', '47 days', u'q027.0_s014.0_comp_v002'),
        (u'q033.0_s001.0', '1 minutes', u'q033.0_s001.0_comp_v001'),
        (u'q040.0_s009.0', '1 hours', u'q040.0_s009.0_comp_v001'),
        (u'q042.0_s013.0', '22 minutes', u'q042.0_s013.0_comp_v001'),
        (u'q045.0_s003.0', '7 minutes', u'q045.0_s003'),
        (u'q048.0_s004.0', '21 minutes', u'q048.0_s004.0_comp_v001'),
        (u'q050.0_s000.5', '22 minutes', u'q050.0_s000.5_comp_v001'),
        (u'q064.0_s001.0', '69 days', u'q064.0_s001.0_comp_v001'),
        (u'q066.0_s001.5', '18 hours', u'q066.0_s001.5_comp_v001'),
        (u'q067.0_s009.0', '1 minutes', u'q067.0_s009.0_comp_v002'),
        (u'q080.0_s005.2', '4 minutes', u'q080.0_s005.2_comp_v001'),
        (u'q084.0_s011.0', '28 days', u'q084.0_s011.0_comp_v001'),
        (u'q103.0_s002.0', '27 minutes', u'q103.0_s002.0_comp_v001'),
        (u'q106.0_s002.0', '92 days', u'q106.0_s002.0_comp_v001'),
        (u'q106.0_s009.0', '85 days', u'q106.0_s009.0_comp_v001'),
        (u'q106.0_s011.0', '89 days', u'q106.0_s011.0_comp_v001'),
        (u'q106.0_s013.0', '89 days', u'q106.0_s013.0_comp_v001'),
        (u'q111.0_s001.0', '46 minutes', u'q111.0_s001.0_comp_v001'),
        (u'q119.0_s001.0', '8 minutes', u'q119.0_s001.0_comp_v001'),
        (u'q120.0_s001.0', '13 minutes', u'q120.0_s001.0_comp_v001'),
        (u'q122.0_s005.0', '15 minutes', u'q122.0_s005.0_comp_v002'),
        (u'q126.0_s011.0', '3 minutes', u'q126.0_s011.0_comp_v001'),
        (u'q126.0_s019.0', '28 days', u'q126.0_s019.0_comp_v001'),
        (u'q127.0_s017.0', '5 minutes', u'q127.0_s017.0_comp_v001')]

def set_tags_descr():
	give_fuck = {}
	for shot,diff,version in SHAT:
		if shot in give_fuck:
			shot
		give_fuck[shot] = [diff, version]

	from qshot.api._base import resolve
	shots = resolve('Shot', [x[0] for x in SHAT], 'solan2')
	shots = dict((x['code'],x) for x in shots)
	shots
	for c,s in shots.items():
		#s.add_tag('Deiff time')
		if s.tagstr:
			s.tagstr = 'Diff Time#'+s.tagstr
		else:
			s.tagstr = 'Diff Time'
		fuck = give_fuck[c]

	##	if s.description and s.description.strip():
	##		s.description = 'Diff %s (%s)\n%s' % (fuck[0],fuck[1],s.description)
	##	else:
	##		s.description = 'Diff %s (%s)' % (fuck[0],fuck[1])
		print(s.code, s.tagstr, '---', s.description.replace('\n',' '))

	import qshot.sql.model as m
	m.commit()
	s

#set_tags_descr()

import os, time

def get_shitboing():
	import qshot.api.db as db
	def get_shit():
		data = db.execute_query("SELECT code,modified,version_id,path_base,filetype FROM Versionfiles")
		vfiles = dict((x['version_id'],[]) for x in data)
		for x in data:
			vfiles[x['version_id']].append(x)

		result = {}
		for v_id, filelist in vfiles.items():
			files = {}
			for f in filelist:
				stem = os.path.splitext(f['code'])[0]
				files.setdefault(stem, [])
				files[stem].append(f)
			result[v_id] = files
		return result

	vfiles = get_shit()

	TOO_MANY = {}
	TOO_FEW = {}
	for vid, files in vfiles.items():
		for stem, frames in files.items():
			if len(frames)==1:
				TOO_FEW.setdefault(vid, {})
				TOO_FEW[vid][stem] = frames
			elif len(frames)>2:
				TOO_MANY.setdefault(vid, {})
				TOO_MANY[vid][stem] = frames

	paths_too_few = []
	for vid, files in TOO_FEW.items():
		#paths_too_few.append(
		print(files.keys()[0])

	DIFF_DATE = {}
	for vid, files in vfiles.items():
		for stem, frames in files.items():
			if len(frames)==2:
				if frames[0]['modified'] > frames[1]['modified']:
					delta = frames[0]['modified'] - frames[1]['modified']
				else:
					delta = frames[1]['modified'] - frames[0]['modified']
				seconds = delta.seconds
				#if seconds < 0:
				#	seconds = seconds * -1
				if seconds > 60:
					DIFF_DATE.setdefault(vid, {})
					tx_1 = '%s: %s' % (frames[0]['filetype'], frames[0]['modified'])
					tx_2 = '%s: %s' % (frames[1]['filetype'], frames[1]['modified'])
					DIFF_DATE[vid][stem] = (seconds, tx_1, tx_2, delta, frames)

	from qshot.lib.helpers import time_pretty
	entries = []
	FISFTUCK = []
	for vid, data in DIFF_DATE.items():
		diffs = [x[3] for x in data.values()]
		diffs = sorted(diffs)
		#print diffs[0],diffs[-1]
		#continue
		entry = data.values()[0]
		seconds, a,b, delta, frames = entry
		#daff = sorted([str(diffs[0]).split(',')[0], str(diffs[-1]).split(',')[0]])
		pretty = time_pretty(diffs[-1], False).split(',')[0]
		stem = os.path.splitext(os.path.splitext(frames[0]['code'])[0])[0]
		FISFTUCK.append((frames[0]['code'][:13], pretty, stem))
		entries.append(frames[0]['code'].ljust(40,'.')+ ' '+str(diffs[-1]).split(',')[0] + '  -- '+pretty + ' difference')
	print('\n'.join(sorted(entries)))
	DIFF_DATE

"""
IGNORE         q122.0_s005.0_comp_v001
IGNORE         q122.0_s005.0_comp_v001
MISSING 1 JPG  q042.0_s002.0_v001
IGNORE         q126.0_s019.0_comp_v001
MISSING 1 JPG  q009.0_s001.0_comp_v001.0150
IGNORE         q119.0_s001.0_comp_v001_test
IGNORE         q009.0_s004.0_v001_0075
IGNORE         q051.0_s002.2_comp_v001.0054
"""


##if __name__=='__main__':
##	get_shitboing()

import qshot.api.db as db
from qshot.sql.model import Version
import datetime as dt
from qshot.lib.qpath.fastwalk import fastwalk

class VersionFilesScanner():
	"""TODO: Ignore tmp mov etc"""
	ROOT = 'C:/qvisten/solan2'
	#ROOT_REPLACE = 'C:/qvisten/solan2'
	#versiondir = r'footage/q002.0/shots/q002.0_s001.0/output_comp/v001'
	#frames = {}
	#all_files = []

	#db.execute_query("SELECT id,code,path_base,path_Root from Version WHERE step='comp' and projectname='solan2' and retired=0
	STATEMENT = ("INSERT INTO `qshot3`.`versionfiles` (`path_root`, `path_base`, `code`, "
	             "`created`, `modified`, `filetype`, `size`, `size_mb`, `last_seen`, `version_id`, `seqname`) "
	             "VALUES "
	             "('{path_root}', '{path_base}', '{code}', '{created}', '{modified}', "
	             "'{filetype}', '{size}', '{size_mb}', '{last_seen}', {version_id}, '{seqname}')")
	def __init__(self):
		self.TIME_TOTAL = time.time()
		self.TOTAL_FILES = 0
		self.inserts = []
		self.result = []

	def run(self, commit=True):
		self.sequences = db.execute_query(("SELECT id,code from Sequence WHERE projectname='solan2' "
		                             " AND retired=0 AND code NOT IN ('q200.0', 'q201.0', 'q202.0', 'q203.0', 'q204.0', 'q205.0', 'q666.6') "
		                             " ORDER BY code"))
		for seq in self.sequences:
			self.do_sequence(seq, commit)


	def do_sequence(self, sequence, commit=True):
		versions = db.execute_query(("SELECT * From Version WHERE projectname='solan2' "
		                       " AND code LIKE '{0}%' and step='comp'").format(sequence['code']))
		for version in versions:
			if not version['path_root']:
				continue
			self.do_version(sequence, version)


	def do_version(self, seq, version, commit=True):
		#global TOTAL_FILES, TIME_TOTAL
		import time
		tm = time.time()
		frames = []
		path_base = os.path.dirname(version['path_base'])
		path = version['path_root'] +'/'+ path_base
		for root, dirs, files in fastwalk(path, False):
			root, dirs, files
			for f, stat in files:
				if f=='Thumbs.db':
					continue
				if f.lower().endswith('tmp') or f.lower().endswith('mov'):
					continue
				data = {
				    'path_root': version['path_root'],
				    'path_base': path_base,
				    #'filename ': f,
				    'code':     f,
				    'filetype': f.split('.')[-1],
				    'created':  dt.datetime.fromtimestamp(stat.st_ctime),
				    'modified': dt.datetime.fromtimestamp(stat.st_mtime),
				    'size':     stat.st_size,
				    'size_mb':  (stat.st_size / 1024.0) / 1024.0,
				    'last_seen': dt.datetime.now(),
				    'version_id': version['id'],
				    'seqname': seq['code']
				}
				frames.append(self.STATEMENT.format(**data))
		tm_scan = round(time.time()-tm, 3)

		if not frames:
			return

		tm = time.time()
		#for f in frames:
		if commit:
			results = []
##			for f in frames:
##				results.append(db.execute_query(f, precommit=qshot._NOCOMMIT))
			result = db.execute_query(frames)
		self.inserts.extend(frames)

		tm_insert = round(time.time()-tm, 3)
		self.TOTAL_FILES += len(frames)
		self.result.append(
		    '%s %i files - scan: %s, insert: %s, total: %s - shitbang: %s f, %s min'\
		      % (version['code'], len(frames), tm_scan, tm_insert, tm_scan+tm_insert,
		         self.TOTAL_FILES, round((time.time()-self.TIME_TOTAL)/60, 1)))
		print(self.result[-1])




if __name__=='__main__':
	scan = VersionFilesScanner()
	scan.run()
	scan

"""
+-------------------------+-------+------------+-------------+--------------+---------------+
|                 version | files | batch/none | single/none | batch/commit | single/commit |
+-------------------------+-------+------------+-------------+--------------+---------------+
| q002.0_s014.0_comp_v001 |   147 |      0.013 |       0.071 |         0.02 |         1.146 |
| q002.0_s001.0_comp_v001 |   108 |       0.01 |       0.052 |        0.018 |         0.923 |
| q002.0_s010.0_comp_v001 |   144 |      0.012 |       0.067 |         0.02 |         1.138 |
| q002.0_s015.0_comp_v001 |   372 |      0.031 |       0.177 |         0.04 |         2.852 |
| q002.0_s006.0_comp_v001 |   121 |      0.014 |        0.06 |        0.018 |         0.953 |
| q002.0_s012.0_comp_v001 |   134 |      0.011 |       0.067 |        0.018 |         1.045 |
| q002.0_s017.0_comp_v001 |   184 |      0.015 |       0.088 |        0.027 |          1.42 |
| q002.0_s007.0_comp_v001 |   213 |      0.018 |       0.104 |        0.026 |         1.663 |
| q002.0_s008.0_comp_v001 |    86 |      0.007 |       0.043 |        0.015 |         0.688 |
| q002.0_s002.0_comp_v001 |   134 |      0.015 |       0.065 |        0.019 |         1.035 |
| q002.0_s018.0_comp_v001 |   111 |       0.01 |       0.056 |        0.019 |          1.16 |
| q002.0_s016.0_comp_v001 |   330 |      0.027 |       0.161 |        0.037 |         2.669 |
| q002.0_s013.0_comp_v001 |   164 |      0.014 |        0.08 |        0.022 |         1.277 |
| q002.0_s009.0_comp_v001 |    75 |      0.007 |       0.035 |        0.015 |         0.612 |
| q002.0_s003.0_comp_v001 |   192 |      0.017 |       0.093 |        0.024 |         1.489 |
| q002.0_s004.0_comp_v001 |   185 |      0.016 |        0.09 |        0.023 |         1.433 |
+-------------------------+-------+------------+-------------+--------------+---------------+

SPEED TEST
	tt = TIMES[version['code']] = {'version': version['code'], 'files': len(frames)}
	tm = time.time()
	for f in frames:
		db.execute_query(f, precommit=True)
	tt['single/commit'] = round(time.time()-tm, 3)

	tm = time.time()
	for f in frames:
		db.execute_query(f, precommit=qshot._NOCOMMIT)
	tt['single/none'] = round(time.time()-tm, 3)

	tm = time.time()
	db.execute_query('; '.join(frames), precommit=True)
	tt['batch/commit'] = round(time.time()-tm, 3)

	tm = time.time()
	db.execute_query('; '.join(frames), precommit=qshot._NOCOMMIT)
	tt['batch/none'] = round(time.time()-tm, 3)

import qshot.lib.prettytable as pt
tablekeys = ["version", "files", "batch/none", "single/none", "batch/commit", "single/commit"]
x = pt.PrettyTable(tablekeys)
for k in tablekeys:
	x.align[k] = "r"
for row in TIMES.values():
	x.add_row([row[k] for k in tablekeys])
"""

##JUST_ONE = {}
##MORE_THAN_TWO = {}
##AGE_DIFF = {}
##OK = {}
### check for imseqs that arent just pair of hires and proxy
##LOG_just_one = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\api\versionfiles__just_one.txt')
##LOG_more_than_two = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\api\versionfiles__more_than_two.txt')
##for files in frames.values():
##	if len(files)==1:
##		LOG_just_one.write(files[0][1]+'\n', append=True)
##	elif len(files) > 2:
##		LOG_more_than_two.write(files[0][1]+'\n', append=True)
##	else:
##		OK.append(files)
