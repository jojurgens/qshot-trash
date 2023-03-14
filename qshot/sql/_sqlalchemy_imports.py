import sys
import qshot

##if 'dev' in __file__.lower():
##	import sys
##	sys.path.insert(0, r'C:\qvisten_pipeline\qshot\qshot_2.7.9\external\sqlalchemy')
##	import sqlalchemy

if qshot._PY3:
	try:
		import pymysql
	except:
		sys.path.append(r'S:\pipeline\qscripts\vendor\python')
		sys.path.append(r'S:\pipeline\qscripts\vendor\python3')
		import pymysql
	pymysql.install_as_MySQLdb()
	import MySQLdb


try:
	import sqlalchemy
except ImportError:
	sys.path.insert(1, r'C:\qvisten_pipeline\qshot\qshot_2.7.9\external\sqlALchemy')
	import sqlalchemy

# Swallow annoying SqlAlchemy unicode warning
import warnings
annoying_warning = 'Unicode type received non-unicode bind param value'
if not ('SRE_Pattern' in str(warnings.filters[0][1])
			and warnings.filters[0][1].pattern == annoying_warning):
	warnings.filterwarnings("ignore", message=annoying_warning)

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
