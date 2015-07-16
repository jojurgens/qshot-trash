import os, time
from qshot.reader2 import find_versions
import qshot.sql.helpers as sqh
from qshot.sql.model import Version
import datetime as dt
dt.timedelta
from qshot.lib.qpath.fastwalk import fastwalk
ROOT = 'C:/qvisten/solan2'
versiondir = r'footage/q002.0/shots/q002.0_s001.0/output_comp/v001'
frames = {}
all_files = []

#sqh.execute("SELECT id,code,path_base,path_Root from Version WHERE step='comp' and projectname='solan2' and retired=0
STATEMENT = ("INSERT INTO `qshot3`.`versionfiles` (`path_root`, `path_base`, `code`, "
             "`created`, `modified`, `filetype`, `size`, `size_mb`, `last_seen`, `version_id`, `seqname`) "
             "VALUES "
             "('{path_root}', '{path_base}', '{code}', '{created}', '{modified}', "
             "'{filetype}', '{size}', '{size_mb}', '{last_seen}', {version_id}, '{seqname}')")

TIME_TOTAL = time.time()
TOTAL_FILES = 0

def do_version(seq, version):
	global TOTAL_FILES, TIME_TOTAL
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
			frames.append(STATEMENT.format(**data))
	tm_scan = round(time.time()-tm, 3)

	if not frames:
		return

	tm = time.time()
	for f in frames:
		sqh.execute(f, precommit=False)
	tm_insert = round(time.time()-tm, 3)
	TOTAL_FILES += len(frames)
	print version['code'], '%i files - scan: %s, insert: %s, total: %s - shitbang: %s f, %s min'\
	      % (len(frames), tm_scan, tm_insert, tm_scan+tm_insert,
	         TOTAL_FILES, round((time.time()-TIME_TOTAL)/60, 1), )


def do_sequence(sequence):
	versions = find_versions(project='solan2',
		                     sequences =  [sequence],
		                     step = ['comp'])
	for version in versions:
		if not version['path_root']:
			continue
		do_version(sequence, version)

if __name__=='__main__':
	sequences = sqh.execute(("SELECT id,code from Sequence WHERE projectname='solan2' "
	                         " AND retired=0 AND code NOT IN ('q200.0', 'q201.0', 'q202.0', 'q203.0', 'q204.0', 'q205.0', 'q666.6') "
	                         " ORDER BY code"))
	for seq in sequences:
		do_sequence(seq)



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
		sqh.execute(f, precommit=True)
	tt['single/commit'] = round(time.time()-tm, 3)

	tm = time.time()
	for f in frames:
		sqh.execute(f, precommit=False)
	tt['single/none'] = round(time.time()-tm, 3)

	tm = time.time()
	sqh.execute('; '.join(frames), precommit=True)
	tt['batch/commit'] = round(time.time()-tm, 3)

	tm = time.time()
	sqh.execute('; '.join(frames), precommit=False)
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
