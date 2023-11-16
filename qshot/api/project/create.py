from __future__ import print_function, absolute_import
from datetime import date
import re

import qshot
import qshot.core.exceptions
import qshot.config as CONFIG
from qshot.lib.helpers import str_safe
from ..cache import ProjectCache, ProjectCache2

def create_project(code,
				   name           = '',
				   fps            = qshot.constants.FPS_DEFAULT,
				   year           = date.today().year,
				   assert_unique  = True,
				   path_template  = 2020.0,
				   add_to_session = True,      # Add the project to the current SqlAlchemy session.
				   force          = False,     # Force creation without certain validations.
				   commit         = True,      # Commit the creation to the database.
				   return_type    = 'record',  # The format/type of the return value.
				   **kwargs
				   ): # pyi
	# ToDo: Run validators here. Currently, only done CreateProjectApp/Form do that
	if kwargs.get('id') and not force:
		raise qshot.core.exceptions.CreateEntityError(
			'Project id specified (%s) and `force` not True' % kwargs.get('id')
		)
	if 'project' in kwargs:
		# Pretty common error. Just pop it and pretend like nothing happened
		kwargs.pop('project')

	kwargs.update(**locals())
	[kwargs.pop(k) for k in ('code', 'name', 'kwargs', 'force')]

	if not name:
		if not code:
			raise qshot.exc.ArgumentError('Must specify name or code')
		name = code
		if not force:
			code = str_safe(code.lower())
	if not code:
		code = str_safe(name.lower())

	from .. import create # avoid circular import in py2
	project = create.create(
		'Project', code=code, name=name, called_from_create_function=True, **kwargs
	)
	#ProjectCache.clear()
	#ProjectCache2.clear()
	return project


def create_default_project():
	print('create_default_project')
	from qshot.sql.model import Project

	data = CONFIG.default_projects['qshot_test_project'].copy()
	data.pop('id', None)
	project = Project(**data)
	project.add_to_session()
	project.commit()
	return project