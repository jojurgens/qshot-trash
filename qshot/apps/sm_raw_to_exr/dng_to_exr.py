import time
import subprocess
from qshot import Path

def dng_to_exr(sourcedir, destdir='', imageInfo=None, transformOptions='', overwrite=False):
	files = Path(sourcedir).files('*.dng')
	for i, source in enumerate(files):
		tm = time.time()
		dest = source.replace('.temp', 'exr').replace('.dng', '.exr')
		skip = False
		if not dest.exists() and not overwrite:
			print '    dng>exr:  %i of %i' % (i+1, len(files)),
			convert_dng(source, dest)
		else:
			print 'Skip %i of %i' % (i+1, len(files))

##		# downres camera jpg (gotta figure out how to just convert exr wihout getting too dark)
##		jpg_dest = dest.replace('.exr','.jpeg')
##		if not jpg_dest.exists() or overwrite:
##			imagemagick = "C:\qvisten_pipeline\programfiles\graphics\ImageMagick-6.7.6-OpenEXR-1.6.1\convert.exe"
##			jpg_source = source.replace('takes_dng','takes_raw').replace('.dng','.jpg')
##			cmd = '{imagemagick}  {jpg_source} -resize 2103 {jpg_dest}'.format(**locals())
##			pr = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
##			pr.communicate()
		print ' -',round(time.time()-tm, 3),'seconds'


def convert_dng(source, dest, imageInfo=None, transformOptions=''):
	# convert and crop image to float 16bit-per-channel EXR
	imageInfo = imageInfo or {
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
		   source,
		   round(2103 / (1 - 2 * imageInfo['pushIn'])),
		   transformOptions,
		   dest)
	#print '\n\n',cmd
	Path(dest).parent.mkdir()

	p = subprocess.Popen( cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
	out, err = p.communicate()