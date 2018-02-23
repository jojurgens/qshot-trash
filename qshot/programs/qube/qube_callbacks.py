"""
          'QBDIR': 'C:\\Program Files\\pfx\\qube\\',
          'QBJOBID': '132251',
          'QBPGRPID': '0',
          'QBSUBID': '0',
          'QB_ALLOCATIONS': 'host.processors=1',
          'QB_DIR': 'C:\\Program Files\\pfx\\qube\\',
          'QB_DOMAIN': 'qube',
          'QB_JOBSLOTS': '1',
          'QB_SUPERVISOR': 'qman.qvisten.no',
          'QRENDER_SCRIPT': 'S:\\pipeline\\qscripts\\qScripts_beta\\qscripts\\packages\\qrender\\qrender_2_2\\qrender\\__init__.py',
          'QRENDER_VERSION': '2.2.0g (S:\\pipeline\\qscripts\\qScripts_beta\\qscripts\\packages\\qrender\\qrender_2_2\\qrender\\__init__.py)',
          'QSHOT_VERSION': '3.0-beta11',
          'QUBEGUI_DEFAULTPREFS': 'S:\\pipeline\\qube\\preferences\\qube_guiPreferences.conf',
          'QUBEGUI_STUDIOPREFS': ' ',

"""

import sys, datetime,pprint,os,socket
wing, wingdbstub = False, None
##if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
##	sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
##else:
##	sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')
##try:
##	import wingdbstub
##	wingdbstub.kEmbedded = 1
##
##	Ensure = wingdbstub.Ensure
##	Ensure()
##	print "Wing'a Ding Ding", __file__
##	wing = True
##except Exception as err:
##	print 'Connecting to WingIde failed:'
##	print repr(err)
##	wingdbstub = repr(err)

sys.path.insert(0,  r'S:\pipeline\qscripts\qscripts_current\qscripts\apps')
import qube as qb


import qube_shotgun as qsg
try:
	jobid = ''
	if len(sys.argv)==2:
		jobid = sys.argv[1]
	if not all([x.isdigit() for x in jobid]):
		jobid = os.getenv('QBJOBID')
	jobid = int(jobid)
	job = qb.jobinfo2(id=jobid, agenda=True)[0]
	jobinfo = dict(job).copy()
	agenda = jobinfo['agenda'][:]
	jobinfo['agenda'] = [dict(agenda[0])]
	
	for i, x in enumerate(agenda[1:]):
		x = x.copy()
		del(x['resultpackage'], x['result'])
		jobinfo['agenda'].append(str(x))
	
	output_paths = job.agenda()[0].get('resultpackage', {}).get('outputPaths', '')
	if output_paths:
		output_paths = output_paths.split(',')[0]
	job_status = job.status
	jobinfo = pprint.pformat(dict(job))

	if job.status()=='complete':
		job
except:
	jobid, job_status, output_paths, jobinfo = None,None,None,{}


if __name__=='__main__':
	logfile = r'S:\pipeline\qscripts\log_%s_%s.txt' \
		% (datetime.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'), sys.argv[1])
	with open(logfile, 'w') as log:
		text = """
sys.argv:   {sys_argv}
wing:       {wing}/{wingdbstub}
executable: {executable}
hostname:   {hostname}
--------------------------------------------------------------------------------
job id:     {jobid}
job status: {job_status}
output:     {output_paths}
jobinfo:    {jobinfo}
--------------------------------------------------------------------------------
env:\n{env}
--------------------------------------------------------------------------------
sys.path:\n{sys_path}""".format(sys_argv = sys.argv[1:],
		                        wing = wing, 
		                        wingdbstub = wingdbstub,
		                        executable = sys.executable,
		                        hostname = socket.gethostname(),
		                        jobid = jobid, 
		                        job_status = job_status,
		                        output_paths = output_paths,
		                        jobinfo = jobinfo,
		                        env = pprint.pformat(os.environ.__dict__['data']),
		                        sys_path = '\n'.join(sys.path))
		log.write(text)

