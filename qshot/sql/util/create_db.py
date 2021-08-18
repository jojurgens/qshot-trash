from __future__ import absolute_import

import os, sys, imp
os.environ['CREATING_DB'] = '1'

##sys.path.append('../../')
##from sql.credentials import URL_ROOT
##sys.path.pop(-1)

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

##sys.argv.extend(['-database', URL_ROOT])

import qshot
import sqlalchemy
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
	# -database mysql://root:a@localhost:3306/qshot4
	# -database mysql://qshot_admin:Oksen-krysser-skia-910@10.1.0.42:3306/qshot4_dev
	init()