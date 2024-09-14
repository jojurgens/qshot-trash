import os, sys, imp

import qshot
from qshot import Path
from qshot.apps import qproject
from qshot.qsix import map2

_MODULES = {}
_DEPRECATED_PAGES = ('qube',)

if qshot.TYPE_CHECKING:
	import types

def get_page_module(page_type, projectname, what, default=None):
	# type: (str, str, types.ModuleType|None) -> types.ModuleType
	"""Dynamically import page modules"""

	import qshot # stupid Python
	page_type, what = page_type.lower(), what.lower()
	if 1: # stupid hacks
		if 1:
			if page_type=='mytasks':
				page_type = 'task'
			elif page_type=='playitem':
				# Some tricky hacking here - the PlayList and CutList pages display
				# Play/CutLists in sidebar, but the grid contents are Play/CutItems.
				# All very silly, I'm afraid
				page_type = 'playlist'
			elif page_type=='cutitem':
				page_type = 'cutlist'
			elif page_type=='overview':
				import qshot.entities.project.page.overview as module
				return module
			elif page_type=='myspace':
				import qshot.apps.myspace.gui.myspace_page as module
				return module
			elif page_type.lower() in _DEPRECATED_PAGES:
				deprecated = _get_deprecated_page(page_type, projectname, what)
				if deprecated:
					return deprecated
	# ..................................................................................

	# Look in qshot/projects/gui for an override module.
	# This is only on a page by page basis at this point; for example, we can
	# have a file named `asset_entitytab` in order to override the EntityTabs on
	# the asset page; but we can't override the EntityTabs for every page in the
	# current project
	project_override_dir = (qshot.ROOT + '/projects/%s/gui' % projectname)
	module_name = '%s_%s' % (page_type, what)
	if Path(project_override_dir, module_name+'.py').exists():
		key = '%s-%s' % (projectname, module_name)
		if key in _MODULES:
			return _MODULES[key]
		module = imp.load_module(module_name,
		                         *imp.find_module(module_name, [project_override_dir]))
		_MODULES['%s-%s' % (projectname, module_name)] = module
		return module
	# ..................................................................................

	module = None
	package_dir = qshot.ROOT + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (package_dir, page_type, what)

	# ..................................................................................

	# QProject:
	# Most QProject pages are located in `qshot.apps.qproject.gui.pages`, and are listed
	# in `qproject.ENTITY_TYPES`.
	#
	# We need to add QProject pages to both `qshot.apps.qproject.ENTITY_TYPES`
	# and `qshot.gui.main_pages.PageManager.pages['standalone_pages']`
	#
	# For example, in order to load the `service_page` module, we need to import from
	# `qshot.apps.qproject.gui.pages.service.service_page`
	if (page_type in map2(str.lower, qproject.ENTITY_TYPES)
		and page_type not in ('project', )):
		qproject_page = qshot.ROOT + '/apps/qproject/gui/pages/%s' % page_type
		if os.path.exists(qproject_page):
			package_dir = qproject_page
			module_path = '%s/%s_%s.py' % (qproject_page, page_type, what)
			# NO:
			##if not os.path.exists(module_path):
			##	raise OSError('Cannot find %s' % module_path)
		# Look for single-page modules in qproject/pages
		# too much hassle at this point, but could be useful
		##qproject_pages = qshot.ROOT + '/apps/qproject/gui/pages'
		##if os.path.exists('%s/%s.py' % (qproject_pages, page_type)):
		##	found_module = imp.find_module(page_type, [qproject_pages])
		##	module = imp.load_module(page_type, *found_module)
		##	return module
	# ..................................................................................

	# Module name must use '/' instead of '.' - otherwise we get some strange
	# errors when importing the same modules with standard Python `import`
	module_name = package_dir.split('qshot')[-1]
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in _MODULES:
		module = _MODULES[module_name]
	elif os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [package_dir]))
		_MODULES[module_name] = module
	if not module:
		return default
	return module

def _get_deprecated_page(page_type, projectname, what):
	# Load old deprecated page. This is only for historical purposes,
	# and only available in dev branches
	import qshot
	page_type = page_type.lower()
	if qshot.PACKAGE_ROOT + '/resources/deprecated' not in sys.path:
		sys.path.append(qshot.PACKAGE_ROOT + '/resources/deprecated')

	if page_type=='qube':
		from render_page import get_module
		return get_module(what)
	else:
		deprecated_page_dir = ('%s/resources/deprecated/%s/page'
							   % (qshot.PACKAGE_ROOT, page_type))
		module_name = '%s_%s' % (page_type, what)
		if Path(deprecated_page_dir, module_name+'.py').exists():
			key = '%s-%s' % (projectname, module_name)
			if key in _MODULES:
				return _MODULES[key]
			module = imp.load_module(module_name,
									 *imp.find_module(module_name, [deprecated_page_dir]))
			_MODULES['%s-%s' % (projectname, module_name)] = module
			return module
