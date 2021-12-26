from qshot import Path

_MODULES = {}

def get_page_module(page_type, projectname, what, default=None, modules=None):
	"""Dynamically import page modules"""
	import qshot
	# c:\Python27\Lib\site-packages\numpy\_import_tools.py
	import os
	if modules and what in modules:
		return modules[what]
	import imp
	page_type = page_type.lower()

	# hacks -------------------------------------------------------------------
	if page_type=='mytasks':
		page_type = 'task'
	elif page_type=='playitem':
		# Some tricky hacking here - the PlayList and CutList pages display
		# Play/CutLists in sidebar, but the grid contents are Play/CutItems.
		# All very silly, I'm afraid
		page_type = 'playlist'
	elif page_type=='cutitem':
		page_type = 'cutlist'
	elif page_type=='render':
		# Load old deprecated page. This is only or historical purposes,
		# and only available in dev branches
		sys.path.append(qshot.PACKAGE_ROOT + '/resources/deprecated')
		from render_page import get_module, qube
		module = get_module(what, default)
		return module
	# /hacks ------------------------------------------------------------------

	# Look in qshot/projects/gui for an override module.
	# This is only on a page by page basis at this point; for example, we can
	# have a file named asset_entitytab in order to override the EntityTabs on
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
	module = None
	shitdir = qshot.ROOT + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (shitdir, page_type, what)

	# @import_error_wtf
	# Module name must use '/' instead of '.' - otherwise we get some strange
	# errors when importing the same modules with standard Python `import`
	module_name = shitdir.split('qshot')[-1]
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in _MODULES:
		module = _MODULES[module_name]
	elif os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [shitdir]))
		_MODULES[module_name] = module
	if not module:
		return default
	return module