try:
	import nuke
except:
	import dummy_nuke as nuke

import qread as qr
import qshot.projectpaths as prp
reload(prp)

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