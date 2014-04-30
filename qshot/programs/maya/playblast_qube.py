import os
import time
import socket
from fnmatch import fnmatch
from socket import gethostname
from qshot.lib.qpath import Path #!
import qrender.submit.renderargs as ra
import qrender.submit.submit as qsubmit
reload(ra)
reload(ra)
import qshot

USERNAME = os.environ.get('USERNAME', os.environ.get('USER'))

def get_qube_jobs():
	import apps.qube as qb
	jobs = qb.jobinfo()
	return sorted(jobs, key=lambda x: x['id'])

def purge_jobs(name, preserve=None):
	preserve = preserve or []
	import apps.qube as qb
	from fnmatch import fnmatch

	killjobs = []
	jobs = qb.jobinfo()

	for j in jobs:
		if fnmatch(j['name'], '*%s*' % name)\
		   and j['status'] not in ('killed', 'complete')\
		   and j['id'] not in preserve:
			#prinxt 'purging %s/%s' % (j['id'], j['name'])
			killjobs.append(j)
		#if j['id'] in preserve:
		#	prinxt 'Skip',(j['id'], j['name'])

	if len(killjobs)>10: # just in case someone is being silly
		print 'Cannot kill more than 10 old jobs'
		print '\t' + '\n\t'.join([('%s/%s (%s)' % (j['id'], j['name'], j['status'])) for j in killjobs])
		return []

	for job in killjobs:
		qb.kill(job['id'])

	killed = [('%s/%s (%s)' % (j['id'], j['name'], j['status'])) for j in killjobs]
	print 'Killed obsolete Qube job(s):\n\t' + '\n\t'.join(killed)
	return killjobs

def get_svn_revision():
	import pymel.all as p # oh my god
	try:
		scene = p.sceneName()
		revision = p.mel.system("svn info \"%s\"" % scene)
		if 'Not a versioned' in revision:
			return ' - svn: none'

		if 'Revision: ' in revision:
			revision = revision.split('Revision: ')[-1].split('\r')[0]

		if all([x.isdigit() for x in revision]):
			return int(revision)
		return -1
	except Exception as err:
		print err
		return -666

def get_metadata():
	try:
		import qshot
		metadata = {
			'svn': get_svn_revision(),
			'machine': gethostname(),
			'submitted_from':'qshot.programs.maya.playblast',
			'qshot': '%s (%s)' % (qshot.__version__, qshot.__qscripts_version__),
		}
	except Exception as err:
		metadata = {'error': str(err)}
	return metadata


def submit_rvio(jobname,
                source,
                output_dir,
                output_name,
                cut_in,
                cut_out,
                audio='',
                audio_offset='',
                hosts='',
                test=False):
##	print (r"submit_rvio('%(jobname)s', '%(source)s', '%(output_dir)s', '%(output_name)s', "
##	       r"%(cut_in)i, %(cut_out)i, audio='%(audio)s, audio_offset='%(audio_offset)s)', "
##	       r"hosts='%(hosts)s', test=%(test)s") % locals()

	jobname = 'knutsen: ' + jobname
	if 'playblast' not in jobname:
		jobname += ' playblast'

	ARGS = {'OVERLAY': False,
	        #'batch_done_callback': <bound method ExportMovieWindow.on_batch_done of <qshot.apps.export_movie.gui.ExportMovieWindow object at 0x0AE03588>>,
	        #'batch_start_callback': None,
	        'individual_files': True,
	        #'movie_done_callback': <bound method ExportMovieWindow.on_movie_done of <qshot.apps.export_movie.gui.ExportMovieWindow object at 0x0AE03588>>,
	        #'movie_start_callback': None,
	        #'parent_gui': None,
	        #'pprint': <module 'pprint' from 'c:\python26\lib\pprint.pyc'>,
	        'rv_max_height': 720,
	        'rv_max_width': 1280,
	        'rv_outfps': 24,
	        'rv_outgamma': 0.8,
	        'rv_quality': 0.9,
	        'rv_rthreads': 8,
	        #'sequence_filename': u'',
	        #'sequence_path': u'',
	        'shots': [{'audio': audio,
	                   'audio_offset_frames': audio_offset,
	                   'cut_in': cut_in,
	                   'cut_out': cut_out,
	                   #'edit_in': 0,
	                   #'edit_out': 131,
	                   'image_sequence': source,
	                   'output_dir': output_dir,
	                   'output_name': output_name}],
	        'submit_qube': True}

	import qshot.apps.export_movie.export as export
	exporter = export.ExportMovies(**ARGS)
	exporter.submit()

"""

##	jobname += ' (jpg)'

	# render aguments shared by jpg and mov job
	#qscripts_version = __file__.split('qscripts\\qScripts_')[1].split('\\qscripts')[0]


	{'agendatimeout': 10,
	 'cpus': 1,
	 'groups': 'rvio',
	 'input': '[  "\\\\qfiLe01\\feature\\knutsen\\footage\\q005.0\\shots\\q005.0_s001.0\\output_block\\v001\\q005.0_s001.0_block_v001.#.jpg" 1001-1132  ] ',
	 'kind': 'rvio',
	 'name': 'knutsen: playblast q005.0_s001.0_block_v001 (rvio, jo)',
	 'output': '\\\\qfiLe01\\feature\\knutsen\\editorial\\sequences\\q005.0\\shots\\block\\q005.0_s001.0_block_v001.mov',
	 'package': {'--input': '"\\\\qfiLe01\\feature\\knutsen\\footage\\q005.0\\shots\\q005.0_s001.0\\output_block\\v001\\q005.0_s001.0_block_v001.#.jpg"',
		         '--output': 'N:\\knutsen\\editorial\\sequences\\q005.0\\shots\\block\\q005.0_s001.0_block_v001.mov',
		         '--sound': '""',
		         '-codec': 'avc1',
		         '-o': 'N:\\knutsen\\editorial\\sequences\\q005.0\\shots\\block\\q005.0_s001.0_block_v001.mov',
		         '-outfps': 24,
		         '-outgamma': '0.8',
		         '-quality': '0.9',
		         '-rthreads': '16',
		         '.metadata': {'error': 'No module named pymel.all',
		                       'from_maya': False,
		                       'machine': 'stasjon70',
		                       'qscripts_version': 'release',
		                       'qsubmit_version': 'qSubmit 2.1.2 (release)'},
		         'cmdline': ' "S:\\pipeline\\programfiles\\rv\\rv-win32-x86-3.12.20\\bin\\rvio.exe"  [ "\\\\qfiLe01\\feature\\knutsen\\footage\\q005.0\\shots\\q005.0_s001.0\\output_block\\v001\\q005.0_s001.0_block_v001.#.jpg" 1001-1132 ]  -codec "avc1"  -quality 0.9  -outfps 24  -outgamma 0.8  -rthreads 16  -v -vv  -o "\\\\qfiLe01\\feature\\knutsen\\editorial\\sequences\\q005.0\\shots\\block\\q005.0_s001.0_block_v001.mov"',
		         'executable': 'S:\\pipeline\\programfiles\\rv\\rv-win32-x86-3.12.20\\bin\\rvio.exe',
		         'rangeExecution': 'individual',
		         'regex_errors': "^\\b(Error: SystemExit: 1|Error: Exception:|Error: RuntimeError:|Invalid flag: -)\n^.*\\b(can't get rvio or rv license|No plugin found can read|QTNewDataReferenceFromFullPathCFString() failed|No files in sequence|No matching license,|Out of memory|Please install Apple QuickTime|Failed to execute Python script|ArnoldError|AssertionError|AttributeError|EnvironmentError|FloatingPointError|IOError|ImportError|IndexError|LookupError|NameError|NotImplementedError|OSError|StandardError|SyntaxError|SystemError|SystemExit|TypeError|ValueError|WindowsError)",
		         'regex_highlights': 'writing frame',
		         'regex_outputPaths': '^Writing (.*mov)$',
		         'simpleCmdType': 'RV (rvio)'},
	 'priority': 100,
	 'prototype': 'cmdline',
	 'reservations': 'host.processors=1+,global.rvio_mov=1',
	 'retrysubjob': 5,
	 'retrywork': -1,
	 'status': 'blocked',
	 'timeout': 10,
	 'user': 'jo'}

	args = dict(
		type = 'rvio',
	    #name = 'TEMP',
	   	jobname = jobname,
	    package = {
			'outfps': 24,
	        'frameburn': False,
	        'INPUT': source,
	        'OUTPUT': dest,
	        'metadata': get_metadata()
	    },
	    paths = {},
		range = framerange,
	    groups = 'rvio',
		hosts = hosts,
##		width = 1280,
##		height = 0,
	    retrysubjob  = 5,
	    #retrywork_delay = 30, test this
	    agendatimeout = 10,
	    timeout = 10
	)
"""
##	print 'ARGS'
##	print args
##	rargs = ra.RenderArgs(**args).args
##
##	jobs = []
##	# ERROR: cannot open
##	from copy import deepcopy
##
####	if jpg:
####		#name = jobname + ' (jpg) (rvio, %s)' % USERNAME
####		jpg_args = deepcopy(args)
####		jpg_args.update({
####            #'name': name + (test and ' test' or ''),
####            'priority': 10
####		})
####		jpg_args['package']['OUTPUT'] = str(dest_jpg)
####
####		rargs = ra.RenderArgs(**jpg_args).args
####
####		Path(dest_jpg).parent.mkdir()
####		jobs.extend(qsubmit.Submit._submit_to_qube(rargs))
####
####	if mov:
##	name = jobname + ' (jpg) (rvio, %s)' % USERNAME
##	mov_args = deepcopy(args)
##	mov_args.update({
##        'jobname': mov_args['jobname'].replace('jpg', 'mov') + (test and ' test' or ''),
##        'status': 'blocked',
##        'priority': 100
##    })
##
##	rargs = ra.RenderArgs(**mov_args).args
##	rargs['reservations'] = 'host.processors=1+,global.rvio_mov=1'
##
##	Path(dest).parent.mkdir()
##
##	# submit
##	jobs.extend(qsubmit.Submit._submit_to_qube(rargs))

##	print 'Submitted job(s):\n\t' + '\n\t'.join([('%s/%s' % (j['id'], j['name'])) for j in jobs])
##	purge_jobs(('p2: ' + shotname), [j['id'] for j in jobs])


"""


	def doBackup(self):
		if not self.blastFile.exists():
			self.backupFile = None
			return None

		backupName = self.blastFile.append_date(False).name
		backupFile = Path(self.historyDir, backupName)
		try:
			self.blastFile.rename(backupFile)
		except:
			self.errorMassage()
			return False

		mov = self.blastFile.replace('.avi', '.mov').replace('.AVI', '.mov')
		if mov.exists():
			try:
				mov.rename(backupFile.replace('.avi', '.mov').replace('.AVI', '.mov'))
			except:
				print 'Failed to move QuickTime movie', mov
"""

##def publishBlastData(**kwargs):
##	from .. import publish3
##	from datetime import datetime
##	jobs = {}
##	for j in kwargs['jobs']:
##		jobs[j['name']] = {
##		    'id': j['id'],
##		    #'timesubmit': j['timesubmit'],
##		    #'timesubmit': datetime.now().strftime('%Y-%m-%d %H.%M.%S'),
##		    'type': ('mov','jpg')['.jpg' in j['package']['cmdline']]}
##
##	1

if __name__=='__main__':
	submit_rvio('playblast q005.0_s001.0_block_v001',
	            r"N:\knutsen\footage\q005.0\shots\q005.0_s001.0\output_block\v001\q005.0_s001.0_block_v001.01001.jpg",
	            r"N:\knutsen\editorial\sequences\q005.0\shots\block\q005.0_s001.0_block_v001.mov",
	            '1001-1132', audio='', audio_offset='', hosts='')
