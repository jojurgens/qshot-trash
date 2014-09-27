import time, subprocess

if __name__=='__main__':
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot import Path

def convert_image_sequence(sourcedir, overwrite=None):
		# List all raw files in given folder
	files_raw = Path(sourcedir).files(['*.cr2','*.nef'])
	for i, raw in enumerate(files_raw):
		# run raw > dng > exr > jpg on each frame
		print 'convert fucking frame',raw
		convert_frame(raw.fslash, overwrite)

def convert_frame(raw, overwrite=False):
	tm = time.time()
	#if '/solan2/' in sourcedir:
	if '/solan/' in raw:
		dng_dir = Path(raw.parent.parent.parent.parent, 'dng', raw.parent.parent.name)
	else:
		dng_dir = Path(raw.parent.parent.parent, 'dng', raw.parent.name)

	# Adobe writes the dng to source folder.
	# Move output_dng to dest_dng afterwards
	output_dng = raw.lower().replace('.cr2', '.dng') # adobe writes to sourcefolder; move afterwards
##	dirname = Path(output_dng.parent.parent, '.temp')
	dest_dng = dng_dir / output_dng.name.replace('.cr2', '.dng')

	if not dest_dng.exists() or overwrite:
		# already exists in dest folder (it has been previously converted and moved)
		cr2_to_dng(raw, dest_dng, output_dng)

	exr = dest_dng.replace('.dng', '.exr').replace('dng', 'exr')
	if not exr.exists() or overwrite:
		dng_to_exr(dest_dng, exr)


def cr2_to_dng(raw, dest_dng, output_dng):
	process = subprocess.Popen(
		(r'"S:/pipeline/programfiles/graphics/Adobe DNG Converter.exe" -c "%s"' % raw),
		stdout=subprocess.PIPE, stderr=subprocess.PIPE)
##	print '    raw>dng: %i of %i' % (i+1, len(files_raw)), raw.stem,

	# wait for conversion to finish before moving
	process.communicate()

	# move to destination folder
	output_dng.rename(dest_dng, remove_existing=True)
	#files_dng.append(dest_dng)
	#print round(time.time()-tm, 3)

"""
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=3 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=2 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
"""

IMAGEMAGICK = "C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/convert.exe"

def dng_to_exr(frame_dng, frame_exr,
               imagemagick = IMAGEMAGICK,
               arguments=None,
               transform='',
               lobes = 2,
               blur = '0.75',
               resize = 2103):
	# pushIn = pushIn
	# resizse = round(2103 / (1 - 2 * arguments['pushIn'])),

	cmd = ('"{imagemagick}" "{frame_dng}" '
		   '-define quantum:format=floating-point '
		   '-define quantum:polarity=min-is-black '
		   '-depth 16 '
		   '-background black '
		   '-gravity center '
		   '-filter Lanczos2 '
		   '-define filter:lobes={lobes} '
		   '-define filter:blur={blur} '
		   '-filter Gaussian '
		   '-distort resize {resize} '
		   '"{frame_exr}" ').format(**locals())

	Path(frame_exr).parent.mkdir()
	p = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
	out, err = p.communicate()
	print cmd
	print out
	print
	return out, err

if __name__=='__main__':
	import sys
	path = r'N:\solan2\footage\q045.0\shots\q045.0_s002.0\take\q045-0_s002-0.dgn\q045-0_s002-0_Take_anim1-t1\q045-0_s002-0_anim1-t1_X1'
	path = sys.argv[1]
	convert_image_sequence(path)