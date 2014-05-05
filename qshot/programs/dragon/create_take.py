from qshot import Path

def create_take(projectname, seqname, shotname, layers, audio, audio_offset):
	pass

def create(rootdir, seqname, shotname, layer, takenum, soundFile, endFrame, clipLength):
	args = locals().copy()
	files = []
	for f in FILES:
		f = Path(f.replace(' / ','/').format(**args))
		files.append(f)
		if 'Desktop.ini' in f:
			print 'skip ', f
			continue
		elif f.endswith('.xml'):
			print 'write', f
			f.write(XML.format(**args))
		else:
			print 'mkdir', f
			f.mkdir()
	return files

if __name__=='__main__':
	setup_dragon_project(rootdir = r'N:/solan2/footage/q001.0/takes',
	               seqname = 'q001-0',
	               shotname = 's001-0',
	               takenum = '01',
	               layer = 'anim',
	               soundFile = 'N:/.SyncArchive/solan2/editorial/sequences/q005.0/audio/q005.0_s004.0_v001.wav',
	               endFrame = 99,
	               clipLength = 4124999)

	setup_dragon_project(rootdir = r'N:/solan2/footage/q001.0/takes',
	               seqname = 'q001-0',
	               shotname = 's001-0',
	               takenum = '01',
	               layer = 'clean',
	               soundFile = 'N:/.SyncArchive/solan2/editorial/sequences/q005.0/audio/q005.0_s004.0_v001.wav',
	               endFrame = 99,
	               clipLength = 4124999)
