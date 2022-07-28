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
from __future__ import print_function
from __future__ import division
import subprocess
from qshot.lib.qpath import Path

def batch_cr2_to_dng(sourcedir, overwrite=False):
    files = Path(sourcedir).files('*.cr2')
    for i, cr2 in enumerate(files):
        dng = cr2.lower().replace('.cr2', '.dng')
        if not dng.exists() or overwrite:
            process = subprocess.Popen(
                (r'"C:\Program Files (x86)\Adobe\Adobe DNG Converter.exe" -c "%s"' % cr2),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print(cr2.stem, process.communicate())

def batch_dng_to_exr(sourcedir, destdir='', imageInfo=None, transformOptions='', overwrite=False):
    files = Path(sourcedir).files('*.dng')
    for i, f in enumerate(files):
        shotnum = f.stem.split('_')[1]
        shotname = 'q001.0_s%s.0' % shotnum
        #destdir =
        destdir = destdir or 'N:/hakkebakke_pilot/footage/q001.0/%s/output_anim/v001' % shotname
        dest = Path(destdir, f.stem+'.exr')
        if not dest.exists() or overwrite:
            print('Convert %i of %i' % (i+1, len(files)))
            dng_to_exr(f, dest)
            #dng_to_exr(f, dest.replace('.exr','.jpeg'))
        else:
            print('Skip %i of %i' % (i+1, len(files)))

def dng_to_exr(source, dest, imageInfo=None, transformOptions=''):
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
           round(2103 // (1 - 2 * imageInfo['pushIn'])),
           transformOptions,
           dest)
    #print '\n\n',cmd
    Path(dest).parent.mkdir()

    import subprocess
    p = subprocess.Popen( cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE )
    out, err = p.communicate()
    if p.returncode:
        raise IOError(err)
    if out:
        logging.info(out)
    return dest


if __name__=='__main__':
    batch_cr2_to_dng(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_023', overwrite=False)
    batch_dng_to_exr(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_023', overwrite=False)

    #batch_cr2_to_dng(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_100', overwrite=False)
    #batch_dng_to_exr(r'N:\hakkebakke_pilot\transfer\fromPedri\shot_100', overwrite=False)