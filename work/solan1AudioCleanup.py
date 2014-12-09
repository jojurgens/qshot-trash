import qshot.sql.model as m
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
import qshot.projectpaths.projectpaths as prp
from qshot import Path

def rulleAudio():
	projectpaths = prp.ProjectPaths('rulletrappen', projectdir='N:/rulletrappen')
	SHOTS = m.Shot.find(m.Shot.projectname=='rulletrappen', joinedload=['versions'])
	for shot in SHOTS:
		audio_file = projectpaths.get('audio_sequence', shotname=shot['code'])
		audio_file = Path('N:/rulletrappen/editorial/sequences/%s/audio/%s_v01.wav' % (shot.seqname,shot.seqname))

		if not audio_file.exists():
			name = Path(audio_file).stem.split('.')
			audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
			if not audio_file.exists():
				audio_file = 'AUDIO NOT FOUND'

		#if setvalue:
		shot.audio = audio_file
		shot.audio_offset = shot['edit_in']
		#prinxt shot['audio'], shot['audio_offset']
		for v in shot.versions:
			v.audio = audio_file
			v.audio_offset = shot['edit_in']
	m.Shot.commit()



def solanAudio():
	projectpaths = prp.ProjectPaths('solan', projectdir='N:/solan')
	SHOTS = m.Shot.find(m.Shot.projectname=='solan', joinedload=['versions'])
	for shot in SHOTS:
		if shot.versions:
			audio_file = shot.versions[0].audio
		else:
			continue
##		audio_file = Path('N:/rulletrappen/editorial/sequences/%s/audio/%s_v01.wav' % (shot.seqname,shot.seqname))
##
##		if not audio_file.exists():
##			name = Path(audio_file).stem.split('.')
##			audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
##			if not audio_file.exists():
##				audio_file = 'AUDIO NOT FOUND'
##
##		#if setvalue:
		shot.audio = audio_file
		shot.audio_offset = None
		#prinxt shot['audio'], shot['audio_offset']
##		for v in shot.versions:
##			v.audio = None
##			v.audio_offset = None
	m.Shot.commit()

if __name__=='__main__':
	rulleAudio()