"""
Hey,

Ok, process is:

Convert to DNG using Adobe DNG Convertor, then convert to EXR using image magick.

Here's the python code that does it:

================

    if common.isRawFileExtension( os.path.splitext( imageFilePath )[1] ):
        # convert image to dng
        dngFilePath = os.path.join( outDir, "TEMP.dng" )
        if os.name == 'nt':
            cmd = "\"%s\" -u -l -d \"%s\" -o \"%s\" \"%s\"" % ( raw2dngCmd, outDir, "TEMP.dng", imageFilePath )
        else:
            cmd = "\"%s\" -u -l -d \"%s\" -o \"%s\" \"%s\"" % ( raw2dngCmd, outDir, "TEMP.dng", imageFilePath )
        p = subprocess.Popen( cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
        out, err = p.communicate()
        if p.returncode:
            raise IOError( err )
        if out:
            logging.info( out )
        workFilePath = dngFilePath
    else:
        workFilePath = imageFilePath

    if imageInfo['pushIn'] == None:
        imageInfo['pushIn'] = 0
    if not imageInfo['aspect']:
        imageInfo['aspect'] = 16.0 / 9.0

    # transform options
    transformOptions = ""
    if imageInfo['transformPortrait']:
        transformOptions += " -rotate 90 "
    if imageInfo['transformMirror']:
        transformOptions += " -flop "
    if imageInfo['transformRotate']:
        transformOptions += " -flip -flop "

    # convert and crop image to float 16bit-per-channel EXR
    cmd = "\"%s\" \"%s\" -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -resize %d %s \"%s\"" % (
        convertCmd
        ,workFilePath
        ,round(2048 / (1 - 2 * imageInfo['pushIn']))
        ,transformOptions
        ,outFileExr2k
    )
    p = subprocess.Popen( cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
    out, err = p.communicate()
    if p.returncode:
        raise IOError( err )
    if out:
        logging.info( out )

================

So DNG Converter params are:
Adobe DNG Converter.exe -u -l -d <out dir> -o <out filename> <raw file>
And image magick params are:
convert <dng file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -resize <2048 / (1 - 2 * pushIn)> <any of -rotate 90 -flip -flop> <exr file>

Hope that helps!,
Jon
"""
import time
import subprocess
from qshot.lib.qpath import Path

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
			print '    cr2>dng: %i of %i' % (i+1, len(files_raw)), cr2.stem,

			# wait for conversion to finish before moving
			process.communicate()

			# move to destination folder
			output_dng.rename(dest_dng)
			files_dng.append(dest_dng)
			print round(time.time()-tm, 3)
	return files_dng


def batch_dng_to_exr(sourcedir, destdir='', imageInfo=None, transformOptions='', overwrite=False):
	files = Path(sourcedir).files('*.dng')
	for i, source in enumerate(files):
		tm = time.time()
		dest = source.replace('takes_dng', 'takes_exr').replace('.dng', '.exr')
		skip = False
		if not dest.exists() or overwrite:
			print '    dng>exr:  %i of %i' % (i+1, len(files)),
			dng_to_exr(source, dest)
		else:
			print 'Skip %i of %i' % (i+1, len(files))

		# downres camera jpg (gotta figure out how to just convert exr wihout getting too dark)
		jpg_dest = dest.replace('.exr','.jpeg')
		if not jpg_dest.exists():
			imagemagick = "C:\qvisten_pipeline\programfiles\graphics\ImageMagick-6.7.6-OpenEXR-1.6.1\convert.exe"
			jpg_source = source.replace('takes_dng','takes_raw').replace('.dng','.jpg')
			cmd = '{imagemagick}  {jpg_source} -resize 2103 {jpg_dest}'.format(**locals())
			pr = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

		print ' -',round(time.time()-tm, 3),'seconds'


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
		   round(2103 / (1 - 2 * imageInfo['pushIn'])),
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


if __name__=='__main__':
	total_time = time.time()
	cr2_dirs = Path(r'P:\GoreTex\goretex_lucywalker\footage\raw\takes_raw').dirs()
	for i, d in enumerate(cr2_dirs):
		print '\n\n',('-'*150)
		print 'CONVERT %i OF %i' % (i+1, len(cr2_dirs))
		files_dng = batch_cr2_to_dng(d, overwrite=False)
		if files_dng:
			dng_dir = files_dng[0].parent
			batch_dng_to_exr(dng_dir, overwrite=False)
	print 'DONE', round(time.time()-total_time, 3)
	total_time

	#batch_cr2_to_dng(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_100', overwrite=False)
	#batch_dng_to_exr(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_100', overwrite=False)