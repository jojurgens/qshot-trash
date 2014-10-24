import sys, time, subprocess, uuid
sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts')
import apps.qube as qb
sys.path.pop(0)
try:
	from qrender import config as rconfig
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	from qrender import config as rconfig

def submit_move_job(shotname):
	range_str = '1-%i' % take['length_real']
	args = {
		    'name': str('Solan2 move '+shotname),
		    'cpus':          1,
		    'prototype':     'cmdline',
		    'priority':      666,
		    'prod_show':     'solan2',
	        'group':         'sm',
		    'reservations':  'host.processors=1+',
		    'package' : {
		        'cmdline':        r"S:\pipeline\qscripts\qshot\qshot_2_3_2\qshot\programs\dragon\move_takes.py "+shotname,
		        'prototype':     'cmdrange'
		        }
		}
	job = qb.submit(args)
	return job

if __name__=='__main__':
	submit_move_job(