import sys

if sys.version_info.major==3:
	import pymysql
	pymysql.install_as_MySQLdb()

def sqlalchemy_import_hacks():
	from _qshot_bootstrap import _IS_MAYA, _IS_HOUDINI, _IS_NUKE
	if any([_IS_MAYA, _IS_HOUDINI, _IS_NUKE]):
		# SqlAlchemy 1.x crashes in Maya and Nuke, unless it has been built against it.
		# So for now, we'll use 0.9.8
		try:
			import MySQLdb
		except ImportError:
			sys.path.append(r'S:\pipeline\qscripts\vendor\python')
			import MySQLdb
		sys.path.insert(1, r'C:\qvisten_pipeline\qs'+'hot\qshot_2.7.9\external\sqlalchemy')

	import sqlalchemy

	# Swallow annoying SqlAlchemy unicode warning
	import warnings
	annoying_warning = 'Unicode type received non-unicode bind param value'
	if not ('SRE_Pattern' in str(warnings.filters[0][1])
		        and warnings.filters[0][1].pattern == annoying_warning):
		warnings.filterwarnings("ignore", message=annoying_warning)
	return sqlalchemy

try:
	import sqlalchemy
except ImportError:
	sqlalchemy_import_hacks()
	import sqlalchemy

from sqlalchemy import not_, or_, and_, or_
from sqlalchemy import or_ as OR, and_ as AND, not_ as NOT
from sqlalchemy import Table, Column, BigInteger, Integer, Float, String, Boolean
from sqlalchemy import Unicode, Text, Date, DateTime, PickleType, ForeignKey
from sqlalchemy import and_, or_, __version__, func
from sqlalchemy.dialects.mysql import VARCHAR
import sqlalchemy.orm as orm
import sqlalchemy.sql as sql
import sqlalchemy.sql.expression as expression
from sqlalchemy.orm import validates, relationship, backref, deferred #, reconstructor#, synonym  backref,
from sqlalchemy.ext.declarative import declarative_base, declared_attr

SQA_1_4 = sqlalchemy.__version__.startswith('1.4')
