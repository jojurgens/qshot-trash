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


def submit_rvio(shotname, source, dest, dest_jpg, framerange, audio='', audio_offset='',
                hosts='', test=False, mov=True, jpg=True):
	print (r"submit_rvio('%(shotname)s', '%(source)s', '%(dest)s', '%(dest_jpg)s', '"
	       r"%(framerange)s', audio='%(audio)s, audio_offset='%(audio_offset)s)', "
	       r"hosts='%(hosts)s', mov=%(mov)s, jpg='%(jpg)s'") % locals()

	if test:
		source = '%s.#.png' % source

	jobname = 'p2: ' + shotname
	if 'playblast' not in shotname:
		jobname += ' playblast'
	jobname += ' (jpg)'

	# render aguments shared by jpg and mov job
	#qscripts_version = __file__.split('qscripts\\qScripts_')[1].split('\\qscripts')[0]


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
		width = 1280,
		height = 0,
	    retrysubjob  = 5,
	    #retrywork_delay = 30, test this
	    agendatimeout = 10,
	    timeout = 10
	)
	print 'ARGS'
	print args
	rargs = ra.RenderArgs(**args).args

	jobs = []
	# ERROR: cannot open
	from copy import deepcopy

	if jpg:
		#name = jobname + ' (jpg) (rvio, %s)' % USERNAME
		jpg_args = deepcopy(args)
		jpg_args.update({
            #'name': name + (test and ' test' or ''),
            'priority': 10
		})
		jpg_args['package']['OUTPUT'] = str(dest_jpg)

		rargs = ra.RenderArgs(**jpg_args).args

		Path(dest_jpg).parent.mkdir()
		jobs.extend(qsubmit.Submit._submit_to_qube(rargs))

	if mov:
		name = jobname + ' (jpg) (rvio, %s)' % USERNAME
		mov_args = deepcopy(args)
		mov_args.update({
            'jobname': mov_args['jobname'].replace('jpg', 'mov') + (test and ' test' or ''),
	        'status': 'blocked',
	        'priority': 100
	    })

		rargs = ra.RenderArgs(**mov_args).args
		rargs['reservations'] = 'host.processors=1+,global.rvio_mov=1'

		Path(dest).parent.mkdir()

		# submit
		jobs.extend(qsubmit.Submit._submit_to_qube(rargs))

	print 'Submitted job(s):\n\t' + '\n\t'.join([('%s/%s' % (j['id'], j['name'])) for j in jobs])
	purge_jobs(('p2: ' + shotname), [j['id'] for j in jobs])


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
	submit_rvio('q018.0_s001.0 playblast',
	            'N:/pelle2/edit/playblast_temp/q018.0_s001.0_block/q018.0_s001.0_block.1001.png',
	            r'\\qfile01\feature\pelle2\edit\sequences\q018.0\shots\block\q018.0_s001.0_block.mov',
	            'N:/pelle2/footage/q018.0/shots/q018.0_s001.0/output_anim/block/q018.0_s001.0_block.#.jpg',
	            '1001-1063', audio='', audio_offset='', hosts='', mov=True, jpg=True)
