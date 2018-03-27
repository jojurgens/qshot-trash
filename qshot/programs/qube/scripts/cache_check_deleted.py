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
	for projectname in ('solan3','kutoppen'):
		jobs = sqh.execute(("SELECT * FROM renderjob"
			                " WHERE status_override!='deleted'"
		                    " AND id>180000 AND name LIKE '%{}%' ORDER BY id").format(projectname))
		date_columns = ('timesubmit','timestart','timecomplete')
		for i,job in enumerate(jobs):
			#print '-'*100
			#qjob = qb.jobinfo(id=job['id'])
			qjob = qdb.execute_query('SELECT * FROM job WHERE id=%i' % job['id'])
			if not qjob:
				statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
				print ('{statement} /* {time} - {num} of {count} - {name}*/ '
					   .format(time=round(time.time()-tm, 3),
					           statement = statement,
					           num = i+1,
					           count = len(jobs),
					           name = job['name']))
				sqh.execute(statement)
				continue
			if i % 500 == 0:
				print ('/*{time} - id: {id} ({num} of {count}) */ '
					   .format(time=round(time.time()-tm, 3),
					           id = job['id'],
					           num = i+1,
					           count = len(jobs)))

				SESSION.commit()
	print 'Done'

if __name__=='__main__':
	while 1:
		check_deleted()
		print dt.datetime.now()
		time.sleep(3600)