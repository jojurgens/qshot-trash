from __future__ import print_function
import os, sys, imp
os.environ['CREATING_DB'] = '1'
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()


import sqlalchemy
import qshot
import qshot.sql.base as base
import qshot.sql.model

_dbconfig = qshot.database_config
_dbconfig.init(caller='session')
CHARSET = '?charset=utf8'

def init(database  = _dbconfig.database,
         in_memory = _dbconfig._in_memory):

	mysql_url = _dbconfig._mysql_url
	if qshot.sql.CONNECTION_POOLING:
		# Impose a limit on the number of open connections
		from sqlalchemy.pool import QueuePool
		poolclass = QueuePool
	else:
		poolclass = None

	engine = sqlalchemy.create_engine(mysql_url+CHARSET,
                                      echo = True,
                                      convert_unicode = True)

	base.DeclarativeBase.metadata.create_all(engine)

	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)
	session = sessionmaker()
	return session


if __name__=='__main__':
	init()
	del os.environ['CREATING_DB']
	import qshot.sql.session
	import qshot.startup
	qshot.sql.session.setup_session()
	usr1 = qshot.startup.create_default_user('Qshot Admin', 'qshot')
	usr2 = qshot.startup.create_default_user('Unknown User', 'unknown_user')
	#prj = qshot.startup.create_demo_project()
	print(usr1)
	print(usr2)
	#print(prj)