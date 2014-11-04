"""
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=3 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=2 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
"""
import sys, time, subprocess

if __name__=='__main__':
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot import Path

ADOBE_DNG_CONVERTER = "S:/pipeline/programfiles/graphics/Adobe DNG Converter.exe"
IMAGEMAGICK = "C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/convert.exe"
LOBES = 2
BLUR = '0.75'


def convert_frame(raw, overwrite=False, dng_only=False):
	raw = Path(raw).fslash

	dng_dir = raw.parent.parent / raw.parent.name+'_exr'

	# Adobe writes the dng to source folder.
	# Move output_dng to dest_dng afterwards
	output_dng = raw.replace('.cr2', '.dng') # adobe writes to sourcefolder; move afterwards
##	dirname = Path(output_dng.parent.parent, '.temp')
	dest_dng = dng_dir / output_dng.name.replace('.cr2', '.dng')

	exr = dest_dng.replace('dng', 'exr')
	exr = dest_dng.replace('dng', 'exr')
	print 'Converting to', exr

	print '-'*120
	print 'CR2:         ', raw
	print 'OUTPUT DNG:  ', output_dng
	print 'DEST DNG:    ', dest_dng
	print 'EXR:         ', exr
	print '-'*120

	# raw > dng
	if not dest_dng.exists() or overwrite:
		# already exists in dest folder (it has been previously converted and moved)
		cr2_to_dng(raw, dest_dng, output_dng)
		if not dest_dng.exists():
			print 'Dng doesnt exist man'
		print 'Converted dng: '+dest_dng
	else:
		print 'Dng already exists', dest_dng

	if dng_only:
		return

	# dng > exr

	if not exr.exists() or overwrite:
		dng_to_exr(dest_dng, exr)

	print 'delete dng', dest_dng
	if not os.getenv('KEEP_DNG'):
		dest_dng.remove()


def cr2_to_dng(raw, dest_dng, output_dng):
	cmd = '"%s" -c "%s"' % (ADOBE_DNG_CONVERTER, raw)
	process = subprocess.Popen(cmd,
		                       stdout=subprocess.PIPE,
		                       stderr=subprocess.PIPE)
	print 'Converting raw to dng: %s' % raw.stem
##		print '    raw>dng: %i of %i' % (i+1, len(files_raw)), raw.stem,

	# wait for conversion to finish before moving
	process.communicate()

	# move to destination folder
	print 'Move'
	print '     ',output_dng
	print '     ',dest_dng
	print 'output_dng exists: ',output_dng.exists()
	output_dng.rename(dest_dng, remove_existing=True)

##	except WindowsError:
##		print 'Renaming file failed; retrying with UNC paths'
##		output_dng = output_dng.replace('C:/qvisten/solan2', r'\\smfile01\feature\solan2')
##		dest_dng   = dest_dng.replace('C:/qvisten/solan2', r'\\smfile01\feature\solan2')
##		output_dng.rename(dest_dng, remove_existing=True)

	print 'dest_dng  exists:  ',dest_dng.exists()
	#files_dng.append(dest_dng)
	#print round(time.time()-tm, 3)


def dng_to_exr(frame_dng, frame_exr,
               imagemagick = IMAGEMAGICK,
               arguments=None,
               transform='',
               lobes = LOBES,
               blur = BLUR,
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
	print cmd
	Path(frame_exr).parent.mkdir()
	print 'Convert dng to exr'
	print '   ' + frame_exr
	p = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
	out, err = p.communicate()
	if err:
		raise RuntimeError(err)
	print out


if __name__=='__main__':
	frame = sys.argv[1]
	convert_frame(frame, True)