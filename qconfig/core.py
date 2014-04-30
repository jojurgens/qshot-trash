import os, sys
import __main__
try:
	DOMAIN = os.environ['USERDOMAIN']
except:
	DOMAIN = 'balle'

sys.path.append('/media/TERRA1/SYNC/S/pipeline/qScripts/qScripts_current/qscripts')
#sys.path.append('/media/TERRA1/SYNC/S/pipeline/qScripts/qScripts_current/qscripts/packages/qpath')


#default_site = 'qvisten'
#DEFAULT_SITE = __main__.__dict__.get('__DEFAULT_SITE__', default_site)
DEFAULT_SITE = 'qvisten'
setattr(__main__, '__DEFAULT_SITE__', DEFAULT_SITE)

def get_site_dir_files():
	sitefiles = {}
	here = os.path.dirname(__file__)
	for pth in os.listdir(here+'/sites'):
		site_folder = here+'/sites/'+pth
		if os.path.isdir(site_folder)\
		   and os.path.exists(site_folder+'/__init__.py'):
			sitefiles[pth] = []
			for f in os.listdir(site_folder):
				if f.endswith('.py') and f!='__init__.py':
					sitefiles[pth].append(os.path.splitext(f)[0])
			if not sitefiles[pth]:
				del(sitefiles[pth])
	return sitefiles


if not hasattr(__main__, '__SITES__'):
	SITES = get_site_dir_files()
	setattr(__main__, '__SITES__', SITES)
else:
	SITES = __main__.__SITES__


def import_module(site, name, default_only=False):
	'''Import module of given name.

	http://stackoverflow.com/questions/211100/pythons-import-doesnt-work-as-expected
	'''
	# SITES Contains a list of modules in each site folder, for example
	# {'main_studio': ['drives', 'main', 'programs'], 'other_studio': ['drives']}
	# If current studio is 'other_studio' import the 'drives' module from that folder
	# and the rest from the default folder
	if name in SITES[site] and not default_only:
		# for example sites='other_studio', name='myScript' > import sites.other_studio.myScript
		name = 'sites.%s.%s' % (site, name)
	elif name in SITES[DEFAULT_SITE]:
		# for example sites='', name='myScript' > import sites.main_studio.myScript
		name = DEFAULT_SITE+'.'+name
	else:
		# for example sites='' > import myScript
		pass

	module = __import__(name)

	components = name.split('.')
	print name
	print module
	print components
	for comp in components[1:]:
		print module
		print comp
		mod = getattr(module, comp)
		print mod
		print
	return mod


##def import_module2(name, called_from):
##	'''Import module of given name.
##
##	http://stackoverflow.com/questions/211100/pythons-import-doesnt-work-as-expected
##	'''
##	called_from = os.path.dirname(called_from)
##	here = os.path.dirname(__file__)
##
##	if name in SITES[site] and not default_only:
##		# for example sites='jo', name='myScript' > import sites.joju.myScript
##		name = 'sites.%s.%s' % (site, name)
##	elif name in SITES[DEFAULT_SITE]:
##		# for example sites='', name='myScript' > import sites.qvisten.myScript
##		name = DEFAULT_SITE+'.'+name
##	else:
##		# for example sites='' > import myScript
##		pass
##
##	module = __import__(name)
##
##	components = name.split('.')
##	for comp in components[1:]:
##		mod = getattr(module, comp)
##	return mod


if __name__=='__main__':
	'''Site specific configs. When running this any other place than Qvisten, for
	example on a computer at home, import from the corresponding sites folder
	rather than the main qconfig folder.

	TODO: Automate importing from sites folder if file exists.
	'''
	def get_all():
		return {
			'main': main,
			'script_paths': script_paths,
			'drives': drives,
			'drives_data': drives.get_all(),
			'programs': programs
			}
	import qconfig.sites.balle as site
	dir(site)

	module_drives = import_module(DOMAIN, 'drives')
	module_drives = import_module(DOMAIN, 'programs')
	1