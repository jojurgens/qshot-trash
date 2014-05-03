import sys
if 'qvisten_pipeline' in __file__:
	sys.path.insert(0, r'C:\qvisten_pipeline\qshot\external\sqlalchemy')
import sqlalchemy
from sqlalchemy import not_, or_, and_, or_
from sqlalchemy import Column, Integer, Float, String, Unicode, Text, Boolean
from sqlalchemy import Date, DateTime, PickleType, ForeignKey
from sqlalchemy import and_, or_, __version__, func
from sqlalchemy.dialects.mysql import VARCHAR
import sqlalchemy.orm as orm
import sqlalchemy.sql as sql
import sqlalchemy.sql.expression as expression
from sqlalchemy.orm import validates, relationship, backref, deferred #, reconstructor#, synonym  backref,

from sqlalchemy.ext.declarative import declarative_base, declared_attr