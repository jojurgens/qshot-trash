"""
To import this file from any folder: ::

  import imp
  layers = imp.load_module('layers',
                           *imp.find_module('layers', ['N:/knutsen/.config']))
  print layers.LAYER_NAMES


Naming examples:

q001.0_s001.0_render-main-v001
q001.0_s001.0_render-volume-v001
q001.0_s001.0_render-fog-v001
q001.0_s001.0_render-bg-v001
q001.0_s001.0_render-bg_volume-v001
q001.0_s001.0_render-fix_knutsen-v001
q001.0_s001.0_render-fix_ludvigsen-v002
"""
from __future__ import print_function
import os
from qshot.qsix import basestring
from qshot.qsix import range2

IGNORE_CASE = False
LAYER_NAMES_ALLOW_CAPS = False

# Defaults for 3d renders
LAYER_NAMES    = ['main', 'bg', 'volume','fog', 'rain', 'cloud', 'smoke', 'fix', 'fx']
LAYER_PREFIXES = ['bg_', 'fix_', 'fx_', 'custom_']

# Defaults for stop motion renders
SM_LAYER_NAMES    = ['anim1','anim2','clean1','fg1','bg1']
SM_LAYER_PREFIXES = ['anim','clean','fg','bg','moco']


def get_projectconfig_module(projectdir, name):
	import imp
	if not isinstance(projectdir, basestring):
		projectdir = projectdir['path_root']

	project_config_dir = '%s/.config' % projectdir
	project_config = '%s/%s.py' % (project_config_dir, name)
	if os.path.exists(project_config):
		module = imp.load_module(name, *imp.find_module(name, [project_config_dir]))
	else:
		import qshot.config.layers as module # return this module
	return module

def get_layer_names(projectdir, technique):
	module = get_projectconfig_module(projectdir, 'layers')
	config_dir = projectdir + '/.config'
	if hasattr(module, 'LAYER_NAMES'):
		return module.LAYER_NAMES

	if technique == 'Stop Motion':
		return SM_LAYER_NAMES

	return LAYER_NAMES
##	if os.path.exists(config_dir + '/layers.py'):
##		import imp
##		layers = imp.load_module('layers',
##		                         *imp.find_module('layers', [config_dir]))
##		return layers.LAYER_NAMES
##	else:
##		import qshot.config.layers
##		if technique == 'Stop Motion':
##			return qshot.config.layers.SM_LAYER_NAMES
##		return qshot.config.layers.LAYER_NAMES

def get(project, key):
	module = get_projectconfig_module(project, 'layers')
	if hasattr(module, key):
		return module, getattr(module, key)

	import qshot.config.layers as module
	return None, getattr(module, key, None)#LAYER_NAMES_ALLOW_CAPS


def validate_layer_name(project, name):
	import qshot.config.layers as this
	module = get_projectconfig_module(project, 'layers')
	if module is not this\
	   and hasattr(module, 'validate_layer_name'):
		return module.validate_layer_name(name)
	return _validate_layer_name(project, name)



def _validate_layer_name(project, name):
	# todo: This needs project argument
	x, allow_caps = get(project, 'LAYER_NAMES_ALLOW_CAPS')
	x, ignore_case = get(project, 'IGNORE_CASE')
	x, layer_names = get(project, 'LAYER_NAMES')

	if name in layer_names:
		# name is main, bg, volume etc
		return (True, '')

	if not (allow_caps or ignore_case) \
	   and any([x in list('ABCDEFGHIJKLMNOPQRSTUVWXYZ') \
	            for x in list(name)]):
		return (False, 'Name contains uppercase characters')

	for x in ('.','-'):
		if x in name:
			return (False, "Name contains '%s'" % x)

	for x in list(name):
		if (allow_caps or ignore_case):
			legal_chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789'
		else:
			legal_chars = 'abcdefghijklmnopqrstuvwxyz_0123456789'

		if x not in list(legal_chars):
			return (False, 'Name contains illegal character: %s' % x)

	for i in range2(100):
		# name contains v01, v001 etc
		if 'v%02d'%i in name or 'v%03d'%i in name:
			return (False, 'Name contains version number')

	if any([name.startswith(x) for x in LAYER_PREFIXES]) and name not in LAYER_PREFIXES:
		# name starts with approved prefix, and is not *only* the prefix
		return (True, '')

	return (False, ('Name does not match any of the approved layer names or prefixes'))



if __name__=='__main__':
	# unittest:
	for name, expect in [('bg', True),
	                     ('fg', False),
	                     ('bg_volume',True),
	                     ('^%*^%$*',False),
	                     ('volume_bg', False),
	                     ('main_banana', False),
	                     ('custom_banana', True),
	                     ('custom-banana', False),
	                     ('fx_snot', True),
	                     ('fx.snot', False),
	                     ('fx-snot', False),
	                     ('fix_ludvigsen', True),
	                     ('fix_ludvigsen_v001', False),
	                     ('Volume', False)]:

		valid, message = validate_layer_name(name)
		if message:
			print('%s%s' % ((name+':').ljust(20), message))
		if valid is not expect:
			raise AssertionError('%s - expected %s' % (name, expect))