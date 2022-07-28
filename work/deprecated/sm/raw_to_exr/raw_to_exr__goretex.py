from __future__ import print_function
from __future__ import division
import time
import subprocess
from qshot import Path

def batch_cr2_to_dng(sourcedir, overwrite=False):
	files_raw = Path(sourcedir).files('*.cr2') # get cr2 files in source folder
	dest_dir = sourcedir.replace('takes_raw', 'takes_dng') # dng output folder
	files_dng = []
	for i, cr2 in enumerate(files_raw):
		tm = time.time()
		# Adobe writes the dng to source folder.
		# Move output_dng to dest_dng afterwards
		output_dng = cr2.lower().replace('.cr2', '.dng') # adobe writes to sourcefolder; move afterwards
		dest_dng = output_dng.replace('.cr2', '.dng').replace('takes_raw', 'takes_dng')

		if dest_dng.exists() and not overwrite:
			# already exists in dest folder (it has been previously converted and moved)
			files_dng.append(dest_dng)
		else:
			process = subprocess.Popen(
				(r'"C:\Program files (x86)\Adobe\Adobe DNG Converter.exe" -c "%s"' % cr2),
				stdout=subprocess.PIPE, stderr=subprocess.PIPE)
			print('    cr2>dng: %i of %i' % (i+1, len(files_raw)), cr2.stem, end=' ')

			# wait for conversion to finish before moving
			process.communicate()

			# move to destination folder
			output_dng.rename(dest_dng, remove_existing=True)
			files_dng.append(dest_dng)
			print(round(time.time()-tm, 3))
	return files_dng


def batch_dng_to_exr(sourcedir, destdir='', imageInfo=None, transformOptions='', overwrite=False):
	files = Path(sourcedir).files('*.dng')
	for i, source in enumerate(files):
		tm = time.time()
		dest = source.replace('takes_dng', 'takes_exr').replace('.dng', '.exr')
		skip = False
		if not dest.exists() and not overwrite:
			print('    dng>exr:  %i of %i' % (i+1, len(files)), end=' ')
			dng_to_exr(source, dest)
		else:
			print('Skip %i of %i' % (i+1, len(files)))

		# downres camera jpg (gotta figure out how to just convert exr wihout getting too dark)
		jpg_dest = dest.replace('.exr','.jpeg')
		if not jpg_dest.exists() or overwrite:
			imagemagick = "C:\qvisten_pipeline\programfiles\graphics\ImageMagick-6.7.6-OpenEXR-1.6.1\convert.exe"
			jpg_source = source.replace('takes_dng','takes_raw').replace('.dng','.jpg')
			cmd = '{imagemagick}  {jpg_source} -resize 2103 {jpg_dest}'.format(**locals())
			pr = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
			pr.communicate()
		print(' -',round(time.time()-tm, 3),'seconds')


def dng_to_exr(source, dest, imageInfo=None, transformOptions=''):
	# convert and crop image to float 16bit-per-channel EXR
	imageInfo = imageInfo or {
		'pushIn': 0
	}
	cmd = ('"%s" "%s" '
		   '-define quantum:format=floating-point '
		   '-define quantum:polarity=min-is-black '
		   '-depth 16 '
		   '-rotate 90 '
		   '-background black '
		   '-gravity center '
		   '-resize %d %s "%s"')\
		% (r"C:\qvisten_pipeline\programfiles\graphics\ImageMagick-6.7.6-OpenEXR-1.6.1\convert.exe",
		   source,
		   round(2103 // (1 - 2 * imageInfo['pushIn'])),
		   transformOptions,
		   dest)
	#print '\n\n',cmd
	Path(dest).parent.mkdir()

	p = subprocess.Popen( cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
	out, err = p.communicate()
	if p.returncode:
		raise IOError(err)
	if out:
		logging.info(out)
	return dest


def do_folder(d):
	print('\n\n',('-'*150))
	#print 'CONVERT %i OF %i' % (i+1, len(cr2_dirs))
	files_dng = batch_cr2_to_dng(d, overwrite=False)
	if files_dng:
		dng_dir = files_dng[0].parent
		batch_dng_to_exr(dng_dir, overwrite=False)

if __name__=='__main__':
	#do_folder(Path(__file__.parent))
	do_folder(r'P:\GoreTex\goretex_lucywalker\footage\raw\takes_raw\sc03_ANIMpass2_01_X1')

##if __name__=='__main__':
##	total_time = time.time()
##	cr2_dirs = Path(r'P:\GoreTex\goretex_lucywalker\footage\raw\takes_raw').dirs()
##	for i, d in enumerate(cr2_dirs):
##		print '\n\n',('-'*150)
##		print 'CONVERT %i OF %i' % (i+1, len(cr2_dirs))
##		do_folder(d)
##	print 'DONE', round(time.time()-total_time, 3)
##	total_time
##
##	#batch_cr2_to_dng(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_100', overwrite=False)
##	#batch_dng_to_exr(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_100', overwrite=False)