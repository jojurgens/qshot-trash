from __future__ import print_function

DEBUG = {
	'scene': 'N:/knutsen2/footage/q666.0/anim/q666.0_anim.ma',
	'project': 'knutsen2',
	'seqname': 'q666.0',
	'cachefile': r"N:\knutsen2\footage\q666.0\.config\maya_shotlist_2020-01-22_15.42.29.py"
}


class PyNode(object):
	def __init__(self, name):
		self._name = name
	def name(self):
		return self._name


class _MockPyMel(object):
	PyNode = PyNode
	def sceneName(self):
		return DEBUG['scene']

	def getAttr(self, attr):
		if 'horizontalFilmAperture' in attr:
			return 1.4173228346456694
		if 'verticalFilmAperture' in attr:
			return 0.5937795275590552

	def ls(self, **kwarg):
		if kwarg.get('typ', kwarg.get('type'))=='reference':
			return ['N:/knutsen2/asset/vehicle/backpackRock/rig/backpackRock_rig.mb',
					'N:/knutsen2/asset/prop/fish/rig/fish_rig.mb',
					'N:/knutsen2/asset/char/grevling/rig/grevling_rig.mb',
					'N:/knutsen2/asset/char/gudrun/rig/gudrun_rig.mb',
					'N:/knutsen2/asset/char/knutsen/rig/knutsen_rig.mb',
					'N:/knutsen2/asset/char/ludvigsen/rig/ludvigsen_rig.mb',
					'N:/knutsen2/asset/prop/perfumeBottle/rig/perfumeBottle_rig.mb',
					'N:/knutsen2/asset/char/storedyret_head/rig/storedyret_head_chop.mb{2}',
					'N:/knutsen2/asset/char/storedyret_head/rig/storedyret_head_chop.mb{3}',
					'N:/knutsen2/asset/char/storedyret_head/rig/storedyret_head_chop.mb{4}',
					'N:/knutsen2/asset/char/storedyret_head/rig/storedyret_head_chop.mb{5}',
					'N:/knutsen2/asset/char/storedyret_head/rig/storedyret_head_chop.mb{6}',
					'N:/knutsen2/asset/char/storedyret_head/rig/storedyret_head_chop.mb',
					'N:/knutsen2/asset/char/storedyret_head/rig/storedyret_head_chop.mb{1}',
					'N:/knutsen2/asset/vehicle/trainPimped/rig/trainPimped_rig.mb',
					'N:/knutsen2/asset/prop/trayVegetables/rig/trayVegetables_rig.mb',
					'N:/knutsen2/asset/set/tunnelEntrance/rig/tunnelEntrance_rig.mb',]
		else:
			return []

	def referenceQuery(self, ref, filename=True):
		return ref

	def confirmDialog(self, t, m):
		print('%s: %s' %(t, m))

	def waitCursor(self, *x, **xx):
		pass




##class _MockCommands(object):
##	def getAllShotData(self, skipMuted=True):
##		self
p = _MockPyMel()


def getAllShotData(*x, **xx):
	return SHOTS


SHOTS = [{'audio': False,
  'audio_path': u'N:/knutsen2/footage/q058.0/audio/q058.0_s001.0_v001.wav',
  'clip': None,
  'currentCamera': 's001_0_cam',
  'endFrame': 1012.0,
  'message': 'sequencer1',
  'sequenceEndFrame': 11.0,
  'sequenceStartFrame': 0.0,
  'shotName': u'q666.0_s001.0',
  'shotNode': 'q666_0_s001_0',
  'startFrame': 1001.0},
 {'audio': False,
  'audio_path': u'N:/knutsen2/footage/q058.0/audio/q058.0_s002.0_v001.wav',
  'clip': None,
  'currentCamera': 's002_0_cam',
  'endFrame': 2012.0,
  'message': 'sequencer1',
  'sequenceEndFrame': 140.0,
  'sequenceStartFrame': 129.0,
  'shotName': u'q666.0_s002.0',
  'shotNode': 'q666_0_s002_0',
  'startFrame': 2001.0},
 {'audio': False,
  'audioNode': PyNode(u'audio_q666_0_s003_0'),
  'audio_path': u'N:/knutsen2/footage/q058.0/audio/q058.0_s007.0_v001.wav',
  'clip': None,
  'currentCamera': 's007_0_cam',
  'endFrame': 7003.0,
  'message': 'sequencer1',
  'sequenceEndFrame': 605.0,
  'sequenceStartFrame': 603.0,
  'shotName': u'q666.0_s003.0',
  'shotNode': 'q666_0_s003_0',
  'startFrame': 7001.0},
 {'audio': False,
  'audioNode': PyNode(u'audio_q666_0_s004_0'),
  'audio_path': u'N:/knutsen2/footage/q058.0/audio/q058.0_s008.0_v001.wav',
  'clip': None,
  'currentCamera': 's008_0_cam',
  'endFrame': 8007.0,
  'message': 'sequencer1',
  'sequenceEndFrame': 657.0,
  'sequenceStartFrame': 651.0,
  'shotName': u'q666.0_s004.0',
  'shotNode': 'q666_0_s004_0',
  'startFrame': 8001.0},
 ]

EXTRA_SHOT = {'audio': False,
			  'audio_path': u'N:/knutsen2/footage/q058.0/audio/q058.0_s008.0_v005.wav',
			  'clip': None,
			  'currentCamera': 's008_0_cam',
			  'endFrame': 8107.0,
			  'message': 'sequencer1',
			  'sequenceEndFrame': 757.0,
			  'sequenceStartFrame': 751.0,
			  'shotName': u'q666.0_s019.0',
			  'shotNode': 'q666_0_s004_0',
			  'startFrame': 8101.0}


#KEYS = ['clip',
#		'currentCamera',
#		'shotName',
#		'endFrame',
#		'startFrame',
#		'message',
#		'audio_path',
#		'sequenceStartFrame',
#		'shotNode',
#		'sequenceEndFrame',
#		'audio']
#baba = []
#for s in shots_in_scene.values():
#	baba.append(dict((k, s[k]) for k in  KEYS))
#baba = sorted(baba, key=lambda s: s['shotName'])
#baba
