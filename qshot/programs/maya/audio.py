import pymel.all as p
import qshot.programs.maya.commands as qmc
import qshot.programs.maya.sequencer_setup as sequencer_setup
from qshot import Path
SEQUENCE = 'q010.0'
import database_config
assert 'qman' in database_config.mysql_hostname


try:
	# Pqshot 3
	from qshot.api import find
	db_shots = find('Shot', project='odd', seqname=SEQUENCE, query_name='maya_import_audio')
except:
	# qshot 2.4
	from qshot.api.find import find
	db_shots = find('Shot', projectname='odd', seqname=SEQUENCE)
	db_shots.execute()

db_shots = dict((s['code'],s) for s in db_shots)
db_shots[0].audio

# make dict of shotNode, dbShot, audio (set to None by default)
shotNodes = qmc.getShotNodes()
shots = {}
for node in shotNodes: #
	shotname = node.shotName.get()
	shots[shotname] = [node, db_shots[shotname], None]

# import the audio files and link them to the shots
import qshot
qshot.__detailed_version__.strip()
try:
	# delete previous imported audios while testing
	p.delete(shotAudioNodes)
except:
	pass

shotAudioNodes = []
for shotname, (shotNode, dbShot, audioNode) in shots.items():
	if Path(dbShot['audio']).exists():
		audioNode = p.importFile(dbShot['audio'], returnNewNodes=True)
		if not audioNode:
			# pobabkly exists in scene alreay, deal with it later
			continue
		audioNode = audioNode[0]
		audioNode.rename(dbShot['code'].replace('.0','').replace('.','_')+'_audio')
		shots[shotname][2] = audioNode
		#def connectAudio(shotNode, audioNode, audioType='Sequence', setOffset=False):
		sequencer_setup.connectAudio(shotNode, audioNode, 'Shot', setOffset=True)
		shotAudioNodes.append(audioNode)
p.sceneName()
p.fileInfo['audio_per_shot'] = True


import qshot.programs.maya.scene as scene
finfo = p.fileInfo['qshot_version'] = qshot.__detailed_version__.strip()
help(p.fileInfo)

finfo.get('qsho2t_version')
= qshot.__detailed_version__.strip()

"""

import qshot.programs.maya.playlist as qplay
qplay.qPlayList(True)


refresh()
nodesData = {}


p.select(au[1])

p.sceneName().parent.startfile()

import qshot.programs.maya.commands as qmc
for node in qmc.getShotNodes():
"""



"""
import qshot.programs.maya.scene as scene
finfo = p.fileInfo['qshot_version'] = qshot.__detailed_version__.strip()
help(p.fileInfo)

finfo.get('qsho2t_version')
= qshot.__detailed_version__.strip()


import qshot.programs.maya.playlist as qplay
qplay.qPlayList(True)


refresh()
nodesData = {}


p.select(au[1])

p.sceneName().parent.startfile()

import qshot.programs.maya.commands as qmc
for node in qmc.getShotNodes():
"""