try:
	import sqlalchemy
except ImportError:
	# sys.path hacking for Maya and Nuke
	import _qshot_bootstrap
	_qshot_bootstrap.bootstrap_sqalchemy()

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
