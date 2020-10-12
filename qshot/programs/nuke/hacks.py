import os, sys
import qshot
raise qqshot.RAISE_HELL('qshot.puke deprecated!')

if 'nuke' in sys.executable.lower():
	import nuke
else:
	#from startup._debug import DUMMY_NUKE as nuke
	from qnuke.startup._nuke_placeholder import nuke

import qshot.projectpaths as prp
from qshot import Path

def helpWindow():
	p = nuke.Panel('HesteHyl')
	p.addMultilineTextInput('Distribute masterRead Path', "Copy file path on readNode whose name contains 'master' to all other readNodes")
	#p.addMultilineTextInput('Pelle WriteNode Hack', 'Set default file path on <i>two</i> writeNodes, based on name of Nuke file ')
	ret = p.show()


def get_projectname():
	'''Returns project name. Uses environment variable if ``NUKE_PROJECTNAME``
	is set. Otherwise, extracts name from current Nuke file's path.'''
	if os.getenv('NUKE_PROJECTNAME'):
		return os.getenv('NUKE_PROJECTNAME')
	else:
		try:
			return nuke.root()['name'].value().split('/')[1]
		except:
			return ''


def get_seqname():
	'''Returns sequence name. Uses environment variable if ``NUKE_SEQNAME``
	is set. Otherwise, extracts name from current Nuke file's path.'''
	if os.getenv('NUKE_SEQNAME'):
		return os.getenv('NUKE_SEQNAME')
	else:
		try:
			pth = nuke.root()['name'].value()
			filename = os.path.basename(pth)
			return filename.split('_')[0]
		except:
			return ''


def get_shotname():
	'''Returns shot name. Uses environment variable if ``NUKE_SHOTNAME``
	is set. Otherwise, extracts name from current Nuke file's path.'''
	if os.getenv('NUKE_SHOTNAME'):
		return os.getenv('NUKE_SHOTNAME')
	else:
		try:
			pth = nuke.root()['name'].value()
			filename = os.path.basename(pth)
			chunks = filename.split('_')
			return '%s_%s' % (chunks[0], chunks[1])
		except:
			return ''


def create_output_dir(pth):
	pth = os.path.dirname(pth)
	if os.path.exists(pth):
		return pth
	os.makedirs(pth)
	return pth


def open_nukefile(pth='', backup=False, remove_nuke_backup=False):
	# todo: extract to function
	#self.__debug('')
	pth = Path(pth)# or Path(self.nukefile)

	if remove_nuke_backup:
		self._make_backup(pth+'~', True)
		self._make_backup(pth+'.autosave', True)

	if backup:
		self._make_backup(pth, False)

	#nuke.scriptClear()
	try:
		nuke.scriptOpen(pth)
	except RuntimeError as err:
		nuke.message(repr(err))