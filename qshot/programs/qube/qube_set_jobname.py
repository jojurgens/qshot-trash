import datetime as dt
import arnold_info
import qshot.programs.qube._qube as qb
import qshot

def doSHITBANG(jobids):
	piss = arnold_info.main(jobids)
	for job, info in piss:
		info['updated'] = 'Updated %s:' % dt.datetime.now().strftime('%B %d, %H:%M:%S')
		update = {'notes': '{text}\n{updated}\n\n{more_text}'.format(**info),
		          'name': info['new_name']}
		qb.modify(update, job['id'])


if __name__=='__main__':
	jobs = [j['id'] for j in qb.jobinfo(status='running') if 'arnold' in j['name']]
	doSHITBANG(jobs)