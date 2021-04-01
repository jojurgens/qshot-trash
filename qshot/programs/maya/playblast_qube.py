"""
This is TOTALLY deprecated!
"""
from __future__ import print_function
import os, sys, time
import socket
from fnmatch import fnmatch
from socket import gethostname
from qshot.lib.qpath import Path #!
try:
	import qrender.submit.renderargs as ra
	import qrender.submit.submit as qsubmit
except:
	# faen i helvete
	sys.path.append(r'S:\pipeline\qscripts\qscripts_current\qscripts\packages\qrender\qrender_2_3')
	import qrender.submit.renderargs as ra
	import qrender.submit.submit as qsubmit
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
		print('Cannot kill more than 10 old jobs')
		print('\t' + '\n\t'.join([('%s/%s (%s)' % (j['id'], j['name'], j['status'])) for j in killjobs]))
		return []

	for job in killjobs:
		qb.kill(job['id'])

	killed = [('%s/%s (%s)' % (j['id'], j['name'], j['status'])) for j in killjobs]
	print('Killed obsolete Qube job(s):\n\t' + '\n\t'.join(killed))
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
		print(err)
		return -666

def get_metadata():
	try:
		import qshot
		metadata = {
			'svn': get_svn_revision(),
			'machine': gethostname(),
			'submitted_from':'qshot.programs.maya.playblast',
			'qshot': qshot.__version__,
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
	print((r"submit_rvio('{jobname}', '{source}', '{output_dir}', '{output_name}', "
	       r"{cut_in}, {cut_out}, audio='{audio}, audio_offset='{audio_offset})', "
	       r"hosts='{hosts}', test={test}").format(**locals()))

	if 'playblast' not in jobname:
		jobname += ' playblast'

	ARGS = {'OVERLAY': False,
	        'individual_files': True,
	        'rv_max_height': 720,
	        'rv_max_width': 1280,
	        'rv_outfps': [24,25]['kongsberg' in output_dir.lower()],
	        'rv_outgamma': 1.0,
	        'rv_quality': 0.9,
	        'rv_rthreads': 8,
	        'shots': [{'audio': audio,
	                   'audio_offset_frames': audio_offset,
	                   'cut_in': cut_in,
	                   'cut_out': cut_out,
	                   'image_sequence': source,
	                   'output_dir': output_dir,
	                   'output_name': output_name}],
	        'submit_qube': True}

	import qshot.apps.export_movie.export as export
	exporter = export.ExportMovies(**ARGS)
	exporter.submit()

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
if __name__=='__main__':
	submit_rvio('playblast q005.0_s001.0_block_v001',
	            r"N:\knutsen\footage\q005.0\shots\q005.0_s001.0\output_block\v001\q005.0_s001.0_block_v001.01001.jpg",
	            r"N:\knutsen\editorial\sequences\q005.0\shots\block\q005.0_s001.0_block_v001.mov",
	            '1001-1132', audio='', audio_offset='', hosts='')
