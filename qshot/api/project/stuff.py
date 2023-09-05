from __future__ import print_function, absolute_import
from qshot.qsix import basestring
from datetime import date
import re

import qshot
##from qshot.core.exceptions import UniqueNameError
##import qshot.config as CONFIG
##import qshot.lib.helpers as h
##import qshot.sql.model as m
##from qshot.lib.helpers import str_safe
from .. import db
##from .. import cache
##from ..cache import ProjectCache2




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