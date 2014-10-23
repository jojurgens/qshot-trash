from qshot import Path
import apps.qube as qb
try:
	from qrender import config as rconfig
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	from qrender import config as rconfig

if __name__=='__main__':
	PATH = r"C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s009.0\output_comp\v001\q009.0_s009.0_v001.0001.exr"
	PATH = Path(PATH)
	PATH = Path(PATH).splitnum('#', True)
	name = str(PATH.stem.split('.#')[0].split('_#')[0])
	PATH = str(PATH)
	output = PATH.replace('.exr', '.jpeg')
	rvio = 'S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe'

	args = {'name': 'rvio exr to jpg: '+name,
		    'cpus': 5,
		    'agenda_timeout': 60,
		    'retrysubjob':    5,
		    'retrywork':      5,
		    'groups':        'sm', # yeah yeah watev
		    'prototype':     'cmdline',
		    'priority':      25,
		    'reservations': 'host.processors=1+,global.rvio=1',
		    'hosts':         'sm',
		    'package': {'executable':      rvio,
		                'input':            PATH,
		                '-o':               output,
		                '-outsrgb':         1,
		                '-rthreads':        8,
		                '-v':               1,
		                'rangeExecution':   'individual',
		                'simpleCmdType':    'RV (rvio)',
		                'regex_errors':      rconfig.get_regex_errors('rvio'),
		                'regex_highlights':  rconfig.regex_highlights['rvio'],
		                'regex_outputPaths': rconfig.regex_outputPaths['rvio'],
		                'cmdline':           ('"{rvio}" "{PATH}" -o "{output}" '
		                                      '-outsrgb -rthreads 8 -v ').format(**locals())
		            }}
	job = qb.submit(args)[0]