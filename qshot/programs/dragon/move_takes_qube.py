import sys, time, subprocess, uuid, socket
sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts')
import apps.qube as qb
sys.path.pop(0)
try:
	from qrender import config as rconfig
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	from qrender import config as rconfig

def submit_move_job(shotname):
	shotname = str(shotname)
	args = {
		    'name': 'Solan2 move '+shotname,
		    'cpus':          1,
		    'prototype':     'cmdline',
		    'priority':      10,
		    'prod_show':     'solan2',
	        'groups':         'sm',
		    'reservations':  'host.processors=1+,global.olof_palme=6',
		    'package' : {
		        'cmdline':        r"S:\pipeline\qscripts\qshot\qshot_2_3_2\qshot\programs\dragon\move_takes.py "+shotname,
		        'prototype':     'cmdrange'
		        }
		}
	if 'knut' in socket.gethostname():
		job = {'id':-1}
	else:
		job = qb.submit(args)
	print args
	print job
	return job

if __name__=='__main__':
	submit_move_job('q026.0_s015.0')