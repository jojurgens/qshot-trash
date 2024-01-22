from __future__ import print_function, absolute_import
from qshot.qsix import basestring
##from datetime import date
##import re

import qshot
##from qshot.core.exceptions import UniqueNameError
##import qshot.config as CONFIG
##import qshot.lib.helpers as h
##import qshot.sql.model as m
##from qshot.lib.helpers import str_safe
##from .. import db
from .. import cache
##from .cache import ProjectCache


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
	elif any([x in projectname.lower() for x in ('aukrust', 'klypa', 'fullgass')]):
		icon = get_project_icon({'code': 'aukrust'})
	elif 'bukkene' in projectname.lower():
		icon = get_project_icon({'code': 'bukkene'})
	else:
		if isinstance(project, basestring):
			project = cache.ProjectCache.get(project, None)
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
			from .. import cache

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
	elif any([
		x in projectname for x in ('solan', 'aukrust', 'accelerator', 'rekorden', 'fullgass')
	]):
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