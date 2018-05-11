import os,sys,time
import datetime as dt
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.sql.helpers as sqh
from qshot.sql.session import SESSION
import qshot.programs.qube._qb as qb
import qshot.programs.qube.qube_db as qdb


def check_deleted():
	"""Set status_override to 'deleted' on cache records that can no longer be found by Qube's api"""
	tm = time.time()
	for projectname in ('kutoppen', 'solan3'):
		querystr = ("SELECT id,name,status,waiting,running,fucked,complete,timesubmit FROM renderjob"
		            " WHERE status_override='' AND status IN ('blocked','pending','running')"
		            " AND id>210000 AND name LIKE '%{}%' ORDER BY id").format(projectname)
		jobs = sqh.execute(querystr)
		date_columns = ('timesubmit','timestart','timecomplete')
		for i, job in enumerate(jobs):
			##print '%s: %i of %i - %s' % (projectname, i+1, len(jobs), job['name'])
			qjob = qdb.execute_query('SELECT * FROM job WHERE id=%i' % job['id'])
			if not qjob:
				if 'qshot' in job['name']:
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
				elif job['complete'] and not any([job['waiting'],job['running'],job['fucked']]):
					statement = "UPDATE renderjob SET status_override='complete' WHERE id=%i" % job['id']
				elif job['waiting'] and not any([job['complete'],job['running'],job['fucked']]):
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
				elif not job['complete'] and job['fucked']:
					statement = "UPDATE renderjob SET status_override='killed' WHERE id=%i" % job['id']
				elif not job['complete']:
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
				else:
					print '{waiting} {running} {fucked} {complete} - {name}'.format(**job)
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
					#continue
				print ('{statement} /* {time} - {num} of {count} - {name}*/ '
					   .format(time=round(time.time()-tm, 3),
					           statement = statement,
					           num = i+1,
					           count = len(jobs),
					           name = job['name']))
				sqh.execute(statement)

			if i % 500 == 0:
				print ('/*{time} - id: {id} ({num} of {count}) */ '
					   .format(time=round(time.time()-tm, 3),
					           id = job['id'],
					           num = i+1,
					           count = len(jobs)))

				SESSION.commit()
	print 'Done'

"""
SELECT id,NAME,STATUS,status_override,waiting,running,fucked,complete FROM renderjob WHERE NAME LIKE 'kutoppen%arnold%' AND NAME NOT LIKE '%jo)%' AND status_override='deleted'

UPDATE renderjob SET status_override='killed' WHERE NAME LIKE 'kutoppen%arnold%' AND status_override='deleted' AND STATUS='killed'

UPDATE renderjob SET status_override='killed' WHERE NAME LIKE 'kutoppen%arnold%' AND status_override='deleted' AND waiting>0 AND complete>0
"""

if __name__=='__main__':
	while 1:
		check_deleted()
		print dt.datetime.now()
		time.sleep(3600)