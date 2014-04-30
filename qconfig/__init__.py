from qconfig.environment import *
import qconfig.environment as env


##import os
##import __main__
##DEFAULT_SITE = 'qvisten'
##setattr(__main__, '__DEFAULT_SITE__', DEFAULT_SITE)
##
##DOMAIN = os.environ['USERDOMAIN']
##DOMAIN = 'balle'
##
##import core
##
##
##core.import_module(DOMAIN, 'drives')
##
##
##'''Site specific configs. When running this any other place than Qvisten, for
##example on a computer at home, import from the corresponding sites folder
##rather than the main qconfig folder.
##
##TODO: Automate importing from sites folder if file exists.
##'''
##_import_module
##
##
##
##def get_all():
##	return {
##		'main': main,
##		'script_paths': script_paths,
##		'drives': drives,
##	    'drives_data': drives.get_all(),
##	    'programs': programs
##		}
##
##if __name__=='__main__':
##	all = get_all()
##	pass