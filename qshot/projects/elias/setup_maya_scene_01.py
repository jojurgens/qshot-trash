import qshot
from qshot import Path
import qshot.api as api
import qshot.sql.model as m

if qshot.EXECUTABLE=='maya':
	import pymel.all as p
	import qshot.programs.maya.commands as qmc
	import qshot.programs.maya.sequencer_setup as sequencer_setup



##def set_shot_audio(seqname, audio_version):
##	shots = m.Shot.find(m.Shot.projectname=='elias',
##                        m.Shot.seqname==seqname)
##	for s in shots:
##		s.audio = r'N:/elias/footage/%s/audio/%s_v%03d.wav' % (seqname, s.code, audio_version)
##		s.audio_offset = 0
##		print s, s.audio
##	m.Shot.commit()


def import_shot_audio(seqname):
	audio_version = 1
	shots = []
	for s in qmc.getShotNodes():
		shotName = s.shotName.get()
		seqName = shotName.split('_')[0]
		audio = ('N:/elias/footage/%s/audio/%s_v%03d.wav'
		         % (seqName, shotName, audio_version))
		shots.append([shotName, s, audio, Path(audio).exists()])


	result = {}
	for i, (shotName, shotNode, audio, audioExists) in enumerate(shots):
		if audioExists:
			audioNode = p.importFile(audio, returnNewNodes=True)
			if not audioNode:
				# probably exists in scene alreay, deal with it later
				continue
			audioNode = audioNode[0]
			audioNode.rename(shotName.replace('.0','').replace('.','_')+'_audio')
			#sequencer_setup.connectAudio(shotNode, audioNode, 'Shot', setOffset=True)
			p.connectAttr(shotNode.startFrame, audioNode.offset)
			result[shotName] = audio

	p.fileInfo['audio_pipeline'] = 3



def _addInfo(qshotNode, key, value, dataType):
	if dataType=='string':
		p.addAttr(qshotNode, ln=key, dt=dataType)
	else:
		p.addAttr(qshotNode, ln=key, at=dataType)
	p.setAttr(qshotNode+'.'+key, value)
	p.setAttr(qshotNode+'.'+key, lock=True)
	p.fileInfo[key] = value


def add_qshot_info(project, seq, shots):

	shots_in_scene = [x.shotName.get() for x in qmc.getShotNodes()]

	qshotNode = p.createNode('transform', n='_qshot')

	_addInfo(qshotNode, 'qshot_version_scene_setup',
	         qshot.__detailed_version__.strip(), 'string')

	_addInfo(qshotNode, 'audio_pipeline', 3, 'long')
	_addInfo(qshotNode, 'projectname', projectname, 'string')
	_addInfo(qshotNode, 'project_id', project.id, 'long')
	_addInfo(qshotNode, 'seqname', seqname, 'string')
	_addInfo(qshotNode, 'sequence_id', seq.id, 'long')

def save_activity(project, seq, shots):
	pass

if __name__=='__main__':
	projectname = 'elias'
	seqname = 'q002.0'
	PROJECT = api.find_one('Project', code=projectname)
	SEQ = api.find_one('Sequence', code=seqname, project=projectname)
	SHOTS = seq.shots

	import_shot_audio(seqname)
	add_qshot_info(PROJECT, SEQ, SHOTS)

