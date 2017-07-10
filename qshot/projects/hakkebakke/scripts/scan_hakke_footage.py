import time
from qshot.sql.model import Shot
import qshot.sm.footage.scan_plate_footage as smscan
import qshot.entities.version.scan_folders4 as vscan


#import qshot.reader2 as read2
#SEQS = read2.get_seqnames('hakkebakke')
tm = time.time()
SEQNAMES = ['q001.0']
SHOTNAMES =  ['q001.0_s004.0']
SEQNAMES = []
SHOTNAMES =  []
STEPS = ['comp']

joinedload = ['versions','sequence']
if 'denoise' in STEPS or 'cleanup' in STEPS:
	joinedload.append('takes')


if SEQNAMES:
	shots = Shot.find(Shot.seqname.in_(SEQNAMES),
	                  Shot.projectname=='hakkebakke',
	                  joinedload=joinedload)
elif SHOTNAMES:
	shots = Shot.find(Shot.code.in_(SHOTNAMES),
	                  Shot.projectname=='hakkebakke',
	                  joinedload=joinedload)
else:
	shots = Shot.find(Shot.projectname=='hakkebakke',
	                  joinedload=joinedload)

project = shots[0].project
for i, shot in enumerate(shots):
	print '=' * 100
	print shot
	if 'denoise' in STEPS or 'cleanup' in STEPS:
		for y, take in enumerate(shot.takes):
			print '-' * 100
			print '%s (shot %i of %i - take %i of %i)' % (take.code, i+1, len(shots), y+1, len(shot.takes))
			args = {'projectname': project, 'refresh_thumbnail': None, 'commit': True}
			smscan.scan_platedir(take, five_k=False, **args)
			smscan.scan_platedir(take, five_k=True, print_nothing=True, **args)
	if 'comp' in STEPS:
		vscan.scan_shot(project, shot, 'comp')

print 'FINISHED SCAN IN', round(time.time()-tm, 3)

vscan.TIMING['find_versions_on_disk2'] = {'calls': vscan.TIMING['find_versions_on_disk']['calls'],
                                          'time': vscan.TIMING['find_versions_on_disk']['time']- vscan.TIMING['get_subdir_files']['time']}
for k in sorted(vscan.TIMING.keys()):
	v = vscan.TIMING[k]
	print '{0:>27} calls: {1:>3} -  time:{2:>8}'.format(k, v['calls'], round(v['time'],3))



"""
total bitch:
   FINISHED SCAN IN 567.323 - 9

FINISHED SCAN IN 4211.288 - 70
      find_versions_on_disk calls: 2899 -  time:3737.422
     find_versions_on_disk2 calls: 2899 -  time:1689.741
           get_subdir_files calls: 2982 -  time:2047.681
              save_versions calls: 2890 -  time:  59.716
                  scan_shot calls: 983 -  time:1181.689
                 set_master calls: 2879 -  time:   0.511



FINISHED SCAN IN 484.925
      find_versions_on_disk calls: 2899 -  time:  91.602
     find_versions_on_disk2 calls: 2899 -  time:  39.305
           get_subdir_files calls: 2982 -  time:  52.297
              save_versions calls: 2890 -  time:  57.828
                  scan_shot calls: 983 -  time: 120.016
                 set_master calls: 2879 -  time:   0.453

FINISHED SCAN IN 490.082
      find_versions_on_disk calls: 2899 -  time:  98.059
     find_versions_on_disk2 calls: 2899 -  time:  39.362
           get_subdir_files calls: 2982 -  time:  58.697
              save_versions calls: 2890 -  time:  56.513
                  scan_shot calls: 983 -  time: 126.824
                 set_master calls: 2879 -  time:   0.491


FINISHED SCAN IN 495.13 - 8
               _path_banana calls: 2955 -  time:   0.044
 extract_filesystem_version calls: 2955 -  time:   0.314
      find_versions_on_disk calls: 2899 -  time:  92.542
     find_versions_on_disk2 calls: 2899 -  time:  39.699
           get_subdir_files calls: 2982 -  time:  52.843
              save_versions calls: 2890 -  time:  58.549
                  scan_shot calls: 983 -  time: 125.609
                 set_master calls: 2879 -  time:   0.448

"""