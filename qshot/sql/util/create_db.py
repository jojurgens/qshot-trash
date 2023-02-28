from __future__ import absolute_import

import os, imp
os.environ['CREATING_DB'] = '1'

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot
qshot._CREATING_TABLES = True # quickfix for some onscure new bug - don't init events while creating tables
import sqlalchemy
import qshot.sql.base as base
import qshot.sql.model

_dbconfig = qshot.database_config()
_dbconfig.init(caller='session')
CHARSET = '?charset=utf8'

def init(database  = _dbconfig.database,
         in_memory = _dbconfig.sqlite_in_memory):

	database_url = _dbconfig.database_url
	if qshot.sql.config.CONNECTION_POOLING:
		# Impose a limit on the number of open connections
		from sqlalchemy.pool import QueuePool
		poolclass = QueuePool
	else:
		poolclass = None

	engine = sqlalchemy.create_engine(database_url+CHARSET,
                                      echo = True,
                                      convert_unicode = True)

	base.DeclarativeBase.metadata.create_all(engine)

	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)
	session = sessionmaker()
	return session


if __name__=='__main__':
	"""
	DROP TABLE `qshot4_dev`.`role`;
	DROP TABLE `qshot4_dev`.`department`;
	"""
	# -database mysql://root:a@localhost:3306/qshot4
	#import _qshot_bootstrap
	#_qshot_bootstrap.global_argparse()
	init()