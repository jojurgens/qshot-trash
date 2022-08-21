import logging
LOG = logging.getLogger(__name__)

if MAYA:
	import pymel.all as p
	import qshot.programs.maya.commands as commands
	DEBUG = {}
else:
	from . import _publish_shots_mock as mock
	p = mock._MockPyMel()
	commands = mock
	DEBUG = mock.DEBUG

def validate_seq_location(scenepath):
	"""NOT IMPLEMENTED: Assert that the sequence is in the correct folder"""
	pass

def valdidate_seq_shotnames(seqname, shotnames):
	"""NOT IMPLEMENTED: Assert that the sequence part of each shot name matches given ``seqname``"""
	pass

def validate_unique_shotnames(shotNames):
	"""
	Assert that given list of shot names has no duplicates.
	Show ``confirmDialog`` if it does."""
	LOG.debug('')
	dupes = set([x for x in shotNames if shotNames.count(x) > 1])
	if dupes:
		#s = ['','s'][len(dupes)>1]
		p.confirmDialog(t='Error',
		                m=("Multiple shots named %s exist in the scene. "
		                   "Can't continue.\nPlease change the shotName "
		                   "attribute in the Attribute Editor") % ', '.join(dupes))
		p.waitCursor(state=False)
		raise PublishShotsError('Duplicate shot names')


def validate_shotnames(shotNames):
	LOG.debug('')
	from qshot.config.naming import is_shotname
	wrong  = [s for s in shotNames if not is_shotname(s)]
	if wrong:
		ask = p.confirmDialog(
		    t = 'Naming Error',
		    m = ('Some shots do not follow the Qvisten naming convention:\n' +\
		         ', '.join(wrong) +\
		          '\nPlease fix this in the Attribute Editor.\n'),
		    b = ['Ok', 'I don\'t care'],
		    defaultButton = 'Ok',
		    cancelButton = 'Cancel',
		    dismissString = 'Cancel'
		)
		if ask == 'Ok':
			p.waitCursor(state=False)
			raise PublishShotsError('Wrong shot names')
		else:
			ask = p.confirmDialog(
		    t = 'Naming Error',
		    m = 'Are you really sure you want to submit incorrectly named shots to qShot?',
		    b = ['Yes, damnit', 'Cancel'],
		    defaultButton = 'Ok',
		    cancelButton = 'Ok')
			if ask == 'Cancel':
				raise PublishShotsError('Wrong shot names')