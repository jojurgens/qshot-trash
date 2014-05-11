"""

Rename file from dragonframe_script.bat.txt to dragonframe_script.bat

In Dragonframe, go to the Advanced tab of Preferences
and choose this file for Action Script.

Example script showing input arguments
 arguments should be obvious, except "Action"
 which can be one of the following:

"POSITION" is sent whenever Dragonframe moves to a new frame.
  This is probably what you want to use. After shooting
  frame 10, when Dragonframe is ready to capture frame 11, it
  sends "POSITION 11".

"SHOOT" happens immediately before shooting.

"DELETE" happens immediately before deleting.

"CC" is capture complete. There is an additional argument,
  the file name of the main downloaded image.

"FC" is frame complete. There is an additional argument,
  the file name of the main downloaded image.

"TEST" is test shot complete. There is an additional argument,
  the file name of the main downloaded image.

"EDIT" means a timeline edit (cut/copy/paste frames) is
  complete.

"CONFORM" means a conform edits is complete.

echo Production    : %1
echo Scene         : %2
echo Take          : %3
echo Action        : %4
echo Frame         : %5
echo Exposure      : %6
echo Exposure Name : %7
echo Image Path    : %8
"""
import sys
import datetime as dt
from qshot import Path

if __name__=='__main__':
	if sys.argv[4] in ('CC', 'DELETE'):
		text = ('''\
Production    : {1}
Scene         : {2}
Take          : {3}
Action        : {4}
Frame         : {5}
Exposure      : {6}
Exposure Name : {7}
Image Path    : {8}'''.format(*sys.argv))

	Path('c:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\shot.txt').write(text)