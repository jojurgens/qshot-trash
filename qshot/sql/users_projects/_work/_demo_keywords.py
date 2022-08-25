from __future__ import print_function, division

__all__ = ['User', 'Keyword']
import datetime as dt

import sqlalchemy
from sqlalchemy.orm import validates
from sqlalchemy import not_, or_, and_, or_
from sqlalchemy import Column, Unicode, Date, BigInteger, Integer, Float, String, Boolean

from sqlalchemy import Table, Column, Integer, ForeignKey
from sqlalchemy.orm import relationship, backref

import qshot
import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment(default_username='billy.boing')

from qshot.sql import base
from sqlalchemy.ext.associationproxy import association_proxy

Base = base.DeclarativeBase


from qshot.sql.users_projects import User
from qshot.sql.users_projects._work.user_assoc_keywords import Keyword, UserKeyword


user = User('bobby')
keyword = Keyword('keyword1')
pisspule = UserKeyword(keyword, user, 'myVerySpecialKey')
pisspule