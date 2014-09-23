import os, time, subprocess
import apps.qube
from qshot import Path
"""
"S:\pipeline\programfiles\rv\rv-win32-x86-3.12.20\bin\rvio.exe"
[ "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0.dgn\q009-0_s006-0_Take_anim1-t1\exr_X1\q009-0_s006-0_anim1-t1_X1_#.exr"
  "C:\QVISTEN\solan2\editorial\sequences\q009.0\audio\shots\q009.0_s006.0_v001.wav" ]
-overlay textburn "Up Left" "Up Center" "Up Right" "Down Left" "Down Center" "Down Right" 0.8 20.0
-outres 1280 720
-o "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0_anim1-t1_X1.mov"


"S:\pipeline\programfiles\rv\rv-win32-x86-3.12.20\bin\rvio.exe"  "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0.dgn\q009-0_s006-0_Take_anim1-t1\X1_exr\q009-0_s006-0_anim1-t1_X1_#.exr"   -v  -outsrgb  -o  "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0.dgn\q009-0_s006-0_Take_anim1-t1\X1_jpeg\q009-0_s006-0_anim1-t1_X1_#.jpeg"
[ "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0.dgn\q009-0_s006-0_Take_anim1-t1\exr_X1\q009-0_s006-0_anim1-t1_X1_#.exr"
  "C:\QVISTEN\solan2\editorial\sequences\q009.0\audio\shots\q009.0_s006.0_v001.wav" ]
-o "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0_anim1-t1_X1.mov"


		shot['_command_string'] += (' -outres 1280 720 -overlay textburn '
				                    '"%(up_left)s" "%(up)s" "%(up_right)s" '
				                    '"%(down_left)s" "%(down)s" "%(down_right)s" '
				                    '%(transparency)f %(size)f'
				                    ) % rvio_overlay


"""

print r'''"S:\pipeline\programfiles\rv\rv-win32-x86-3.12.20\bin\rvio.exe"
[ "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0.dgn\q009-0_s006-0_Take_anim1-t1\X1_jpeg\q009-0_s006-0_anim1-t1_X1_0001.jpeg"
  "C:\QVISTEN\solan2\editorial\sequences\q009.0\audio\shots\q009.0_s006.0_v001.wav" ]
-v -vv
-crop 0 73 2103 1328
-o "C:\QVISTEN\solan2\footage\q009.0\shots\q009.0_s006.0\take\q009-0_s006-0_anim1-t1_X1.jpeg"
-overlay frameburn 1.0 1.0 10.0
-overlay textburn "q009-0_s006-0 anim1 t1" "" "2014-09-11" "Michael/Janne" "" "" 1.0 10.0
'''.replace('\n', '     ')


from qshot.sql.model import Take
import qshot.programs.dragon.paths as take_paths

take = Take.find_one(Take.projectname=='solan2',
                     Take.code=='q009.0_s006.0_anim1_t1')
takedata = take.extract()
paths = take_paths.get_paths(**takedata)
name = take.code[14:]

frame_cr2  = paths['frame'].replace('.%s','.cr2')
filename = os.path.basename(frame_cr2)[:-3]
frame_dng  = 'C:/qvisten/solan2/footage/.dng_temp/%s/%s' % (os.path.basename(os.path.dirname(frame_cr2)),
                                                            filename+'dng')
frame_exr  = '%s/exr_X1/%s' % (paths['take_dir'], filename+'exr')

print frame_cr2
print frame_dng
print frame_exr

for i, f in enumerate(Path(paths['frame']).parent.files('*.cr2')):
	y = i+1
	cr2_to_dng(frame_cr2 % y, frame_dng % y)
	dng_to_exr(frame_dng % y, frame_exr % y)
frame_cr2
#platepath = '%s/%s/v001/%s_v001.%%04d.exr' % (paths['plate_root'], name)


