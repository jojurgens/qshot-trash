import qshot.sql.model as m
from qshot import Path
if __name__=='__main__':
	shots = m.Shot.find(m.Shot.projectname=='knutsen',
	                    m.Shot.seqname=='q012.0',
	                    joinedload='versions')
	# WHER JOIN VERSIONS.step != animatic

	for s in shots:
		audio_file = "N:/knutsen/editorial/sequences/%s/audio/%s_v00%i.wav" % (s.seqname,s.seqname,5)
		if not Path(audio_file).exists():
			audio_file = "N:/knutsen/editorial/sequences/%s/audio/%s_v00%i.wav" % (s.seqname,s.seqname,4)
		if not Path(audio_file).exists():
			audio_file = "N:/knutsen/editorial/sequences/%s/audio/%s_v00%i.wav" % (s.seqname,s.seqname,3)
		if not Path(audio_file).exists():
			audio_file = "N:/knutsen/editorial/sequences/%s/audio/%s_v00%i.wav" % (s.seqname,s.seqname,2)
		if not Path(audio_file).exists():
			audio_file = "N:/knutsen/editorial/sequences/%s/audio/%s_v00%i.wav" % (s.seqname,s.seqname,1)

		if s.code=='q005.0_s004.0':
			continue
		#for fuck in ('q015.5_s010.0',):
		if s.code in ('q015.5_s010.0','q015.5_s011.0','q015.5_s012.0','q015.5_s013.0','q015.5_s014.0','q015.5_s015.0',):
			audio_file = "N:/knutsen/editorial/sequences/q015.5/audio/%s_v001.wav" % s.code
			s.audio_offset = 0
			s.audio = audio_file

##				for v in s.versions:
##					v.audio = audio_file
##					v.audio_offset = s.edit_in

		else:

			if s.audio != audio_file:
				print 'CHANGE', s.audio, '>', audio_file
				s.audio = audio_file
			if s.audio_offset != s.edit_in:
				print 'CHANGE', s, s.audio_offset,  s.edit_in
			s.audio_offset = s.edit_in
			for v in s.versions:
				v.audio = audio_file
				v.audio_offset = s.edit_in
	m.Shot.commit()



##def find_shots__get_audio(projectname, shot, projectpaths=None, check_file=False, setvalue=True):
##	# pelle: audio sequence
##	#
##	audio_file = "N:/knutsen/editorial/sequences/%s/audio/%s_v001.wav" % (s.seqname,s.seqname)
##	#projectpaths.get('audio_sequence', shotname=shot['code'])
##
##	if check_file:
##		if not audio_file.exists():
##			name = audio_file.stem.splitstr('.')
##			audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
##			if not audio_file.exists():
##				audio_file = 'AUDIO NOT FOUND'
##
##	if setvalue:
##		shot['audio'] = audio_file
##		shot['audio_offset_frames'] = shot['edit_in']
##
####	if shot['version_latest']:
####		shot['version_latest']['audio'] = audio_file
####		shot['version_latest']['audio_offset_frames'] = shot['edit_in']
##
##
##	return {
##        'audio': audio_file,
##        'audio_offset_frames': shot['edit_in']
##    }