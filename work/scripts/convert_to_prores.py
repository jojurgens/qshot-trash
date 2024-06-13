# -*- coding: utf-8-*-

from __future__ import print_function
import sys
import subprocess
from qshot import Path
from qshot.qsix import raw_input

# pathto ffmpeg:
FFMPEG = r"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg-2015-08-13-win64-static\bin\ffmpeg.exe"

# make sure you add spaces at the beginning of each line if you modify this:
COMMAND = (r'"%s" '
           ' -i "SOURCE" '
           ' -vcodec prores_ks '
           ' -profile:v 2 '
           ' -acodec pcm_s16be '
           '"DEST"') % FFMPEG

def convert(source, destdir, overwrite=False):
    source = Path(source)
    dest      = Path(destdir,          source.stem + '.mov')
    dest_temp = Path(destdir, '_TEMP_'+source.stem + '.mov')
    dest.parent.mkdir()
    dest_exists, temp_exists = dest.exists(), dest_temp.exists()
    if dest_exists or temp_exists:
        if overwrite:
            if dest_exists:
                dest.remove()
            if temp_exists:
                dest_temp.remove()
        else:
            print('prores/%s already exists, or is being converted:' % dest.name)
            return
    process = subprocess.Popen(COMMAND.replace('SOURCE', source).replace('DEST', dest_temp))
    process.communicate()
    dest_temp.rename(dest)


if __name__=='__main__':
    #SOURCEFOLDER = r'N:\knutsen\editorial\sequences\q002.0\shots\comp'
    print('Enter the path to a folder containing files you want to convert\n'
           '(or drag and drop a folder into this window).\n\n'
           'The converted movies will be placed in a subfolder named prores\n\n'
           'Note that you can run this script on several machines at the same time,\n'
           'in order to convert a single folder. If any conversion jobs fail, delete\n'
           'the files whose names start with _TEMP_, and try again\n')
    SOURCEFOLDER = raw_input('Source folder: ')
    DESTDIR = SOURCEFOLDER+'\\prores'
    files = Path(SOURCEFOLDER).movies()
    for i,f in enumerate(files):
        print('-'*100)
        print('%i of %i' % (i+1, len(files)))
        convert(f, DESTDIR)
    raw_input('\n\nDone')

