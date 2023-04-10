import sys
import _qshot_bootstrap
_qshot_bootstrap.bootstrap_sqalchemy()

import sqlalchemy
from sqlalchemy import or_ as OR, and_ as AND, not_ as NOT
from sqlalchemy import (
	not_, or_, and_, or_,
	Table, Column, BigInteger, Integer, Float, String, Boolean, DECIMAL, Unicode,
	Text, Date, DateTime, PickleType, ForeignKey, TIMESTAMP
	#__version__
)
from sqlalchemy.dialects.mysql import VARCHAR
import sqlalchemy.orm as orm
from sqlalchemy.orm import validates, relationship, backref, deferred #, reconstructor#, synonym  backref,
import sqlalchemy.sql as sql
import sqlalchemy.sql.expression as expression
from sqlalchemy.ext.declarative import declarative_base, declared_attr

SQA_1_4 = sqlalchemy.__version__.startswith('1.4')
