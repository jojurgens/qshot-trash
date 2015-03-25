import sys
sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
import qb
#sys.path.pop(0) # maybe it's pyd path
from qrender import config as rconfig
from qshot import Path

def add_timeout(args):
	args.update({
	    'callbacks': [{'language': 'qube',
	                   'triggers': 'timeout-work-self-*',
	                   'code': 'fail-work-self'}],
	    'agendatimeout': 1
	    })

def submit_rvio_to_qube(projectname, cmd):
	output = cmd.split('"')[-2]
	name = Path(output).stem
	Path(output).parent.mkdir()
	ARGS = {
	    'name': '%s-%s-(rvio)' % (projectname, name),
	    'cpus': 1, # ?
	    'groups': 'rvio', # yeah yeah watev
	    'prototype': 'cmdline',
	    'priority': 40,
	    'reservations': 'host.processors=1+,global.rvio=1',
	    'callbacks': [{'language': 'qube',
	                   'triggers': 'timeout-work-self-*',
	                   'code': 'fail-work-self'}],
	    'agendatimeout': 1,
	    'prod_show': 'solan2',
	    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
	    'package': {'-o':         cmd.split('"')[-2],
	                '-codec':     cmd.codec,
	                '-quality':   cmd.quality,
	                '-outfps':    cmd.outfps,
	                #'-overlay':   self._get_overlay(frameburn),# temp hack
	                '-rthreads':  cmd.rthreads,
	                '-outgamma':  cmd.outgamma,
	                #'-outres':    cmd.outres,
	                '-v': 1,  # verbose
	                'cmdline': str(cmd),
	                'executable':        cmd.executable,
	                'input':             '[%s]' % cmd.split('[ ')[1].split(' ]')[0],
	                'rangeExecution':    'individual',
	                'simpleCmdType':     'RV (rvio)',
	                'regex_errors':      rconfig.get_regex_errors('rvio'),
	                'regex_highlights':  rconfig.regex_highlights['rvio'],
	                'regex_outputPaths': rconfig.regex_outputPaths['rvio'],
	                #'agendatimeout': 44,
	                }}
	# retrysubjob retrywork retrywork_delay
	try:
		# eventually we'll make it possible to resubmit these jobs in qube, but it
		# doesnt work yet
		ARGS['resize'] = cmd.outres.strip()[8:]
	except:
		pass
	for k, v in ARGS.items():
		if isinstance(v, unicode):
			ARGS[k] = str(v)
	for k, v in ARGS['package'].items():
		if isinstance(v, unicode):
			ARGS['package'][k] = str(v)

	job = qb.submit(ARGS)[0]

	return job