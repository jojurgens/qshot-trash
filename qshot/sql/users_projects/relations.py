from sqlalchemy import Table, Column, Integer, ForeignKey
from sqlalchemy.orm import relationship, backref

from qshot.sql.base import DeclarativeBase
import qshot.sql.helpers as sqh
from qshot.sql import events

from .project import Project
from .user import User

### Here's how to set up a many to many relationship:
##setattr(Project, 'users',
##        relationship(User,
##                    back_populates = 'projects',
##                    secondary = 'x_Project_User',
##                    post_update = True,
##                    lazy = 'select'))
##setattr(User, 'projects',
##        relationship(Project,
##                     back_populates = 'users',
##                     #extension = events.AttributeExtension_ManyToMany(),
##                     secondary = 'x_Project_User',
##                     lazy = 'select'))
##x_Project_User = Table('x_Project_User', DeclarativeBase.metadata,
##                       Column('Project_id', Integer, ForeignKey('Project.id')),
##                       Column('User_id', Integer, ForeignKey('User.id')))

# Normally we use use the helper function `setup_many_to_many` which does
# exactly the same as we just did manually. To achieve the same result, we
# would call...
#
##x_Project_User = sqh.setup_many_to_many(Project, User, lazy='select', print_=True)
#
# We'll be using that unction for the rest of this script...