from __future__ import absolute_import

import os, sys, imp
os.environ['CREATING_DB'] = '1'

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot
import sqlalchemy
import qshot.sql.base as base
import qshot.sql.model

_dbconfig = qshot.database_config()
_dbconfig.init(caller='session')
CHARSET = '?charset=utf8'

def init(database  = _dbconfig.database,
         in_memory = _dbconfig.sqlite_in_memory):

	mysql_url = _dbconfig.mysql_url
	if qshot.sql.config.CONNECTION_POOLING:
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
	"""
	DROP TABLE `qshot4_dev`.`projectuserrole`;
	DROP TABLE `qshot4_dev`.`department`;
	"""
	# -database mysql://root:a@localhost:3306/qshot4
	# -database mysql://qshot_admin:Oksen-krysser-skia-910@10.1.0.42:3306/qshot4_dev
	#import _qshot_bootstrap
	#_qshot_bootstrap.global_argparse()
	init()