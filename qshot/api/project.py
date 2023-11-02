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
from . import db
from . import cache
from .cache import ProjectCache2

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


_validate_project = lambda *x: validate(*x)


def validate(values):
	# Create an ERRORS dict that will hold separate lists of errror messages for specific columns
	ERRORS = {
	    'code': [],
	    'name': [],
	    'year': [],
	    'brand': [],
	    'project_type': [],
	    'department': []
	}
	WARNINGS = {'foo': []}

	# List of less important columns. We'll just remind user that they
	# haven't been set yet. These are not critical while the user is creating
	# the project, but most of them WILL need to be set before actual
	# production can start
	not_so_important = [
	    k for k, v in values.items()
	    if k not in ('code', 'name', 'year', 'project_type', 'department')
	]
	# Different rules apply to feature films vs commercials in certain cases.
	# `brand` is required on commecials, for example, but not needed on
	# features/short films.
	feature_film = values['project_type'] in ('Feature Film', 'Short Film')
	if feature_film:
		not_so_important.append('brand')

	if not values['name']:
		ERRORS['name'].append("Missing required value 'Name'.")

	if not values['department']:
		ERRORS['name'].append("Missing required value 'Department'.")

	if not values['code']:
		ERRORS['code'].append("Missing required value 'Code'.")
	else:
		# Check if code is already in use
		if str_safe(values['code']).lower() in [pr.code for pr in ProjectCache2.all()]:
			ERRORS['code'].append("Code is already used by another project.")

		# Check if `code` contains illegal characters or starts with a number
		if str_safe(values['code']).lower() != values['code'].lower():
			ERRORS['code'].append("Code contains illegal characters.")

		if values['code'][0].isdigit():
			ERRORS['code'].append("Code cannot start with a number.")

	# Check if year is missing or wrongly formatted
	if not values.get('year'):
		ERRORS['year'].append("Missing required value 'Year'.")
	else:
		# Check if year matches the format
		regex = r"^(19|20)\d{2}$"
		happy = re.match(regex, str(values['year']))
		if not happy:
			ERRORS['year'].append("Invalid year.")

	if not feature_film:
		# Check if 'brand' value is missing
		if not values['brand']:
			ERRORS['brand'].append("Missing required value 'Brand'.")

	# Remove empty lists from ERRORS dictionary
	ERRORS = {k: v for k, v in ERRORS.items() if v}

	# Find missing values for columns in not_so_important list
	missing = []
	for k in not_so_important:
		if values[k] in (None, ''):
			if k=='tb':
				missing.append('24/7 id')
			else:
				missing.append(k)
	if missing:
		WARNINGS['foo'].append(
		    'Missing values for %s.\nThese can be set later, but you will'
		    ' not be allowed to start the project until this has been done.'
		    % ', '.join(missing)
		    ) # Add a message for missing values to WARNINGS dictionary

	if '24/7 id' in missing:
		WARNINGS['foo'].append(
		    'Hours will not sync to Tidsnbanken until 24/7 id has been set'
		)

	return ProjectValidationResult(ERRORS, WARNINGS)


def check_similar_names(name='', code='', minimum_similarity=0.6):
	"""Returns list of existing projects with similar name or code"""
	from difflib import SequenceMatcher

	key = 'name' if name else 'code'
	match_against = name or code

	data = [pr[key] for pr in ProjectCache2.all() if pr[key]]

	ratios = [(x, SequenceMatcher(None, x, match_against).ratio()) for x in data]
	ratios.sort(key=lambda x: x[1], reverse=True)
	return [x[0] for x in ratios if x[1] >= minimum_similarity]


class ProjectValidationResult(object):
	def __init__(self, errors=None, warnings=None):
		# type: ( dict | None,  dict | None)
		self.errors = errors or {}
		self.warnings = warnings or {}
		self.valid = len(self.errors) == 0

		text = []
		for key, entries in (
			('errors', self.errors),
			('messages', self.warnings)):
			if entries:
				text.append('\n%s' % key.upper())
				for column in sorted(entries.keys()):
					column_messages = entries[column]
					text.extend(column_messages)
		self.text = '\n'.join(text)

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		self.__dict__[key] = value


class ProjectProperties(object):
	"""Temp hack until we get a new config system in place"""

	_defaults = {
	    'show_in_main_projectmenu': False,
	    'show_in_old_projects_menu': False,
	    'show_first_in_projectmenu': False,
	    'path_template': 2019
	}

	def __init__(self, propts):
		self._property_str = propts
		self.show_in_main_projectmenu = None
		self.show_in_old_projects_menu = None
		self.path_template = None

		property_dict = self._parse_properties(propts or '')
		self.__dict__.update(property_dict)

	def _parse_properties(self, property_str):
		data = {}
		for k in self._defaults.keys():
			data[k] = k in property_str
		data = {
			'path_template': 2020 if 'path_template_2020' in property_str else 2019
		}
		return data

	def overrides(self):
		data = {}
		for k, v in self.__dict__.items():
			if not k.startswith('_'):
				if self._defaults[k] != v:
					data[k] = v
		return data

	def add(self, prop):
		raise NotImplemented('add')

	def remove(self, prop):
		raise NotImplemented('remove')


class ProjectConfig(object):
	"""Uses old db Config table. This is waiting for a refactor, and shouldn't really be used at this point"""
	projects = {}
	all = {}
	def __init__(self, ids=None):
		result = db.execute_query("SELECT * FROM config",
		                          query_name = 'q::api.project.ProjectConfig #59891')
		for res in result:
			self._do_ding_dong(res)
		self.__class__.all = result

	@classmethod
	def get(self, projectname, key, default=qshot._NO_VALUE):
		value = self.projects.get(projectname, {}).get(key)
		if not value:
			if default != qshot._NO_VALUE:
				return default
			return self.projects['default'][key]
		return value

	def get_all(self, key, value_only=False):
		qshot.RAISE_HELL('ProjectConfig')
		entries = []
		for entry in self.all:
			if key==entry['key']:
				entries.append(entry)
		if value_only:
			return [x['value'] for x in entries]
		return entries

	def _do_ding_dong(self, res):
		if res['datatype'] == 'int':
			res['value'] = int(res['value'])
		if res['datatype'] == 'bool':
			res['value'] = res['value'] == '1'
		if res['datatype'] == 'list':
			res['value'] = res['value'].split('#')
			for i, v in enumerate(res['value']):
				if all([x.isdigit() for x in v]):
					res['value'][i] = int(v)
				elif all([(x.isdigit() or (x=='.' and len(v) > 1)) for x in v]):
					res['value'][i] = float(v)
				elif v=='True':
					res['value'][i] = True
				elif v=='False':
					res['value'][i] = False
				elif v=='None':
					res['value'][i] = None

		pname = res['projectname'] or 'default'
		self.__class__.projects.setdefault(pname, {})
		self.__class__.projects[pname][res['key']] = res['value']


_icondir = qshot.Path(qshot.STORAGE, 'misc/project_icons')
if _icondir.exists():
	PROJECT_ICONS = _icondir.files('*png')
else:
	PROJECT_ICONS = []


def guess_project_icon(
    project,
    fallback_to_shitgun_icon_that_needs_to_be_replaced_before_we_can_release_qshot_as_opensource=True,
):
	import qshot.icons2 as qicons

	if not project:
		return qicons.shotgun.Project

	projectname = project if isinstance(project, basestring) else project['code']
	if 'kardemomme' in projectname.lower():
		icon = get_project_icon({'code': 'kardemommeby'})
	elif 'kutoppen' in projectname.lower():
		icon = get_project_icon({'code': 'kutoppen'})
	elif 'aukrust' in projectname.lower():
		icon = get_project_icon({'code': 'aukrust'})
	elif 'bukkene' in projectname.lower():
		icon = get_project_icon({'code': 'bukkene'})
	else:
		if isinstance(project, basestring):
			project = cache.ProjectCache2.get(project, None)
		icon = get_project_icon(project)
	if (
	    not icon
	    and fallback_to_shitgun_icon_that_needs_to_be_replaced_before_we_can_release_qshot_as_opensource
	    ):
		return qicons.shotgun.Project
	return icon


# @qshot.catch_errors
def get_project_icon(project):
	if not project:
		return None
	# FixMe: Scale the icon - task_columns.TaskProjectColumn does that now
	icon = get_project_logo(project['code'])
	if not icon:
		try:
			project['project_type']
		except:
			from . import cache

			project = cache.ProjectCache.get(project['id'])
		import qshot.icons2 as qicons

		icon = qicons.getProjectIcon('project_type', project['project_type'])
	return icon


def get_project_logo(projectname):
	"""
	Returns project logo used in Qshot header AND those that are used in menus.
	If no icon can be found and ``tinyIconFallback`` is True, it will return
	the project type icon instead."""
	import qshot.icons2 as qicons

	if not projectname:
		return None
	projectname = projectname.lower()
	if 'pelle' in projectname:
		return qicons.qvisten.pelle
	elif 'elias' in projectname:
		return qicons.qvisten.elias
	elif 'knerten' in projectname:
		return qicons.qvisten.knerten
	elif 'olsenbanden' in projectname:
		return qicons.qvisten.olsenbanden
	elif 'sabeltann' in projectname:
		return qicons.qvisten.sabeltann
	elif 'knutsen' in projectname:
		return qicons.qvisten.knutsen
	elif any(
	    [x in projectname for x in ('solan', 'aukrust', 'accelerator', 'rekorden', 'fullgass')]
	    ):
		return qicons.qvisten.ludvig
	elif projectname=='odd':
		return qicons.qvisten.odd
	elif 'hakkebakke' in projectname:
		return qicons.qvisten.klatremus
	elif 'rulletrappen'==projectname:
		return qicons.qvisten.rulletrappen
	elif projectname=='big_buck_bunny':
		return qicons.qvisten.big_buck_bunny
	elif projectname in ('all', 'assetlib', 'assetlib_demo'):
		return qicons.qvisten.stratos
	elif 'kongsberg' in projectname:
		return qicons.qvisten.kongsberg
	elif 'kutoppen' in projectname:
		return qicons.qvisten.kutoppen
	elif 'reven' in projectname:
		return qicons.qvisten.reven
	elif 'bukkene' in projectname:
		return qicons.qvisten.bukkene
	elif 'sperm' in projectname:
		return qicons.qvisten.spermageddon
	elif 'kardemomme' in projectname or projectname=='demo_project':
		return qicons.qvisten.kardemommeby
	elif projectname=='pipe':
		return qicons.projects.pipe
	elif any(
	    [
	        x in projectname
	        for x in (
	            'pusling',
	            'emil',
	            'lindgren_gjok',
	            'lindgren_lystiggjok',
	            'lindgren_pippi_musikkvideo',
	            'qore-emil',
	            'lotta',
	        )
	    ]
	    ):
		return qicons.projects.lindgren
	else:
		icon = [f for f in PROJECT_ICONS if f.stem.lower() in projectname]
		if icon:
			return qicons.Icon(icon[0])


def create_default_project():
	print('create_default_project')
	from qshot.sql.model import Project

	data = CONFIG.default_projects['qshot_test_project'].copy()
	data.pop('id', None)
	project = Project(**data)
	project.add_to_session()
	project.commit()
	return project
