from __future__ import print_function, absolute_import
from qshot.qsix import basestring
from datetime import date
import re

import qshot
from qshot.core.exceptions import UniqueNameError
import qshot.config as CONFIG
import qshot.lib.helpers as h
import qshot.sql.model as m
from qshot.lib.helpers import str_safe
from .. import db
from .. import cache
##from .cache import ProjectCache2

def create_project(code,
                   name         = '',
                   #client       = '',
                   project_type = '',
                   technique    = '',
                   status       = '',
                   description  = '',
                   tag_str      = '',
                   start_date   = None, # type: date | None
                   due_date     = None, # type: date | None
                   year         = None, # type: int | None
                   agency       = '',
                   pitch        = False,
                   resolution   = '',
                   fps          = 24,
                   add_to_session = True,
                   commit       = True,
				   **kwargs):
	if 'project' in kwargs:
		# Pretty common error. Just pop it and pretend like nothing happened
		kwargs.pop('project')
	kwargs.update(**locals())
	[kwargs.pop(k) for k in ('code', 'name', 'add_to_session', 'commit', 'kwargs')]

	if not name:
		if not code:
			raise qshot.exc.ArgumentError('Must specify name or code')
		name = code
		code = h.str_safe(code.lower())
	if not code:
		code = h.str_safe(name.lower())

	entity = m.Project(code=code, name=name, **kwargs)
	if add_to_session or commit:
		entity.add_to_session(commit=commit)
	return entity



def create_default_project():
	print('create_default_project')
	from qshot.sql.model import Project

	data = CONFIG.default_projects['qshot_test_project'].copy()
	data.pop('id', None)
	project = Project(**data)
	project.add_to_session()
	project.commit()
	return project
