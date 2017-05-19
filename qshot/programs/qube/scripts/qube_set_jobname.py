import datetime as dt
import time
tm = time.time()
# ------------------------------------------------------------------------------
# set sys.path
if __name__=='__main__':
	import os,sys,imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot.programs.qube.arnold_info as arnold_info
import qb
import qshot

def doSHITBANG(jobids):
	piss = arnold_info.main(jobids, print_=False)
	for job, info in piss:
		info['updated'] = 'Updated %s:' % dt.datetime.now().strftime('%B %d, %H:%M:%S')
		update = {#'notes': '{text}\n{updated}\n\n{more_text}'.format(**info),
		          'name': info['new_name']}
		qb.modify(update, job['id'])
		print job['name']#,'\n',info['new_name'],'\n'

if __name__=='__main__':
	jobs = [j['id'] for j in qb.jobinfo(status=['running','pending']) if 'arnold' in j['name']]
	doSHITBANG(jobs)
	print '%s - qube_set_jobname - %s seconds' % (dt.datetime.now(), round(time.time()-tm, 3))
