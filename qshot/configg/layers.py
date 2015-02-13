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
import os

LAYER_NAMES    = ['main', 'bg', 'volume','fog', 'rain', 'cloud', 'smoke', 'fix', 'fx']
LAYER_PREFIXES = ['bg_', 'fix_', 'fx_', 'custom_']

SM_LAYER_NAMES    = ['anim1','anim2','clean1','fg1','bg1']
SM_LAYER_PREFIXES = ['anim','clean','fg','bg','moco']


def get_layer_names(projectdir, technique):
	config_dir = projectdir + '/.config'
	if os.path.exists(config_dir + '/layers.py'):
		import imp
		layers = imp.load_module('layers',
		                         *imp.find_module('layers', [config_dir]))
		return layers.LAYER_NAMES
	else:
		import qshot.configg.layers
		if technique == 'Stop Motion':
			return qshot.configg.layers.SM_LAYER_NAMES
		return qshot.configg.layers.LAYER_NAMES


def validate_layer_name(name):
	if name in LAYER_NAMES:
		# name is main, bg, volume etc
		return (True, '')

	if any([x in list('ABCDEFGHIJKLMNOPQRSTUVWXYZ') \
	        for x in list(name)]):
		return (False, 'Name contains uppercase characters')

	for x in ('.','-'):
		if x in name:
			return (False, "Name contains '%s'" % x)

	for x in list(name):
		if x not in list('abcdefghijklmnopqrstuvwxyz_0123456789'):
			return (False, 'Name contains illegal character: %s' % x)

	for i in range(100):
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
			print '%s%s' % ((name+':').ljust(20), message)
		if valid is not expect:
			raise AssertionError('%s - expected %s' % (name, expect))