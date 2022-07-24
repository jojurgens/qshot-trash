from __future__ import print_function
import qshot.programs.maya.commands          as commands
import qshot.programs.maya.create_shot       as create_shot
import qshot.programs.maya.playback          as playback
import qshot.programs.maya.playblast         as playblast
import qshot.programs.maya.playblast_gui     as playblast_gui
import qshot.programs.maya.playlist          as playlist
import qshot.programs.maya.publish_shots     as publish_shots
import qshot.programs.maya.sequencer_setup   as sequencer_setup

from qshot.programs.maya.commands          import *
from qshot.programs.maya.create_shot       import *
from qshot.programs.maya.playback          import *
from qshot.programs.maya.playblast         import *
from qshot.programs.maya.playblast_gui     import *
from qshot.programs.maya.playlist          import *
from qshot.programs.maya.publish_shots     import *
from qshot.programs.maya.sequencer_setup   import *

def _check_globals():
	"""Make sure that each module's __all__ isnt missing anything, and that we
	have no identically named functions/classes"""
	_globals = {}
	_exclude = {}
	_uncallable = []
	def check_globals(module):
		for xxx in dir(module):
			if xxx.startswith('_'):
				continue
			thing = getattr(module, xxx)
			if not callable(thing):
				continue
			if xxx in ['DEBUG',
			           'DictMixin',
			           'INFO',
			           'Path',
			           'Project',
			           'Scene',
			           'Sequence',
			           'Shot',
			           'UserList',
			           'WARN',
			           'gethostname',
			           'go_to_start',
			           'install',
			           'main',
			           'odict',
			           'pformat',
			           'ppformat',
			           'refresh',
			           'loggers.getLogger',
			           'sdict']:
				thang = getattr(module, xxx)
				if not callable(thang):
					_uncallable.append(xxx)
				else:
					_exclude[xxx] = module
				continue


			#if any([xxx.startswith(x) for x in ('qshot.','m.'
			modname = str(module).split("'")[1]
			if xxx in _globals:
				_globals[xxx].append(module)
				print(xxx, _globals[xxx])
			else:
				_globals[xxx] = [module]

	check_globals(commands)
	check_globals(create_shot)
	check_globals(playback)
	check_globals(playblast)
	check_globals(playblast_gui)
	check_globals(playlist)
	check_globals(publish_shots)
	check_globals(sequencer_setup)

	_by_module = {}
	for name, entry in _globals.items():
		module = entry[0]
		modname = str(module).split("'")[1]
		_by_module.setdefault(module, [])
		_by_module[module].append(name)

	for module, entries in _by_module.items():
		modname = str(module).split("'")[1]
		#print modname, sorted(entries)

		for x in module.__all__:
			if x not in entries:
				print("WARNING: Unknown name defined in %s.__all__: '%s'" % (modname, x))

		for x in entries:
			if x not in module.__all__:
				print("WARNING: Name not listed in in %s.__all__: '%s'" % (modname, x))

	_globals


_check_globals()