import os, time, subprocess
from qshot import Path

def cr2_to_dng(frame_cr2, frame_dng,  overwrite=True):
	frame_cr2, frame_dng = Path(frame_cr2), Path(frame_dng)
	#files_raw = Path(sourcedir).files('*.cr2') # get cr2 files in source folder
	#dest_dir = sourcedir.replace('takes_raw', 'takes_dng') # dng output folder
	#files_dng = []
	#for i, cr2 in enumerate(files_raw):
	tm = time.time()
	# Adobe writes the dng to source folder.
	# Move output_dng to frame_dng afterwards
	#output_dng = cr2.lower().replace('.cr2', '.dng') # adobe writes to sourcefolder; move afterwards
	#dirname = Path(output_dng.parent.parent, '.temp')
	#frame_dng = dirname / output_dng.name.replace('.cr2', '.dng')

	if frame_dng.exists() and not overwrite:
		# already exists in dest folder (it has been previously converted and moved)
		print 'Already exists:', frame_dng
		#files_dng.append(frame_dng)
	else:
		process = subprocess.Popen(
	        (r'"C:\Program files (x86)\Adobe\Adobe DNG Converter.exe" -c "%s"' % frame_cr2),
	        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
		#print '    cr2>dng:', os.path.basename(frame_cr2)# %i of %i' % (i+1, len(files_raw)), cr2.stem,

		# wait for conversion to finish before moving
		process.communicate()

		# move to destination folder
		#if not os.path,ex
		Path(frame_cr2[:-3]+'dng').rename(frame_dng, remove_existing=True)
		#files_dng.append(frame_dng)
		print round(time.time()-tm, 3)
	#return files_dng



def dng_to_exr(frame_dng, frame_exr, arguments=None, transform=''):
	# convert and crop image to float 16bit-per-channel EXR
	arguments = arguments or {
		'pushIn': 0
	}
	cmd = ('"%s" "%s" '
		   '-define quantum:format=floating-point '
		   '-define quantum:polarity=min-is-black '
		   '-depth 16 '
		   '-background black '
		   '-gravity center '
		   '-resize %d %s "%s"')\
		% (r"C:\qvisten_pipeline\programfiles\graphics\ImageMagick-6.7.6-OpenEXR-1.6.1\convert.exe",
		   frame_dng,
		   round(2103 / (1 - 2 * arguments['pushIn'])),
		   transform,
		   frame_exr)

	Path(frame_exr).parent.mkdir()
	p = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
	out, err = p.communicate()

if __name__=='__main__':
	frame_cr2, frame_dng = sys.argv[1:]


