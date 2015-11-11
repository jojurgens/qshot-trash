import sys
import qshot
### Make sure that *our* version of SqlALchemy is imported
##if 'sqlalchemy' not in sys.path[0]:
##	sys.path.insert(0, qshot.ROOT_EXTERNAL + '/sqlalchemy')

import sqlalchemy
from sqlalchemy import not_, or_, and_, or_
from sqlalchemy import Column, BigInteger, Integer, Float, String, Unicode, Text, Boolean
from sqlalchemy import Date, DateTime, PickleType, ForeignKey
from sqlalchemy import and_, or_, __version__, func
from sqlalchemy.dialects.mysql import VARCHAR
import sqlalchemy.orm as orm
import sqlalchemy.sql as sql
import sqlalchemy.sql.expression as expression
from sqlalchemy.orm import validates, relationship, backref, deferred #, reconstructor#, synonym  backref,

from sqlalchemy.ext.declarative import declarative_base, declared_attr