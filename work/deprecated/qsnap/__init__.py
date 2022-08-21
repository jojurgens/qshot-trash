from __future__ import print_function
import sys as _sys
import os as _os
from .snapshot import *

_HERE = _os.path.dirname(__file__).replace('\\','/')
_MAYA = 'maya' in _sys.executable.lower()


def init_save_ovveride():
	if _MAYA:
		import pymel.all as p
		if p.about(v=True) != '2018':
			print('QLoad Snapshot save override has not been tested with this version of Maya')
		p.optionVar['qload_snapshot'] = 1

		mel = _os.path.normpath(_HERE + '/mel/FileMenu_SaveItem-2018.mel').replace('\\','/')
		print('# QLOAD SNAPSHOT: source "%s";' % mel)
		print('# QLOAD SNAPSHOT: current script: %s' % p.mel.whatIs('FileMenu.mel').split(': ')[-1])
		p.mel.source(mel)

def remove_save_override():
	if _MAYA:
		import pymel.all as p
		if p.about(v=True) != '2018':
			print('QLoad Snapshot save override has not been tested with this version of Maya')

		p.optionVar['qload_snapshot'] = 0
		mel = _os.path.normpath(_HERE + '/mel/FileMenu_SaveItem-orig-2018.mel').replace('\\','/')
		print('source "%s"; // Restore original Mel script' % mel)
		p.mel.source(mel)