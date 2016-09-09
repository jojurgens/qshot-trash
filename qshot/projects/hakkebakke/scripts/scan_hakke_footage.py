import time
from qshot.sql.model import Shot
import qshot.sm.footage.scan_footage as smscan
import qshot.entities.version.scan_folders4 as vscan


#import qshot.reader2 as read2
#SEQS = read2.get_seqnames('hakkebakke')
tm = time.time()
SEQNAMES = []
SHOTNAMES = [] # ['q001.0_s004.0']

if SEQNAMES:
	shots = Shot.find(Shot.seqname.in_(SEQNAMES),
	                  Shot.projectname=='hakkebakke',
	                  joinedload=['takes'])
elif SHOTNAMES:
	shots = Shot.find(Shot.code.in_(SHOTNAMES),
	                  Shot.projectname=='hakkebakke',
	                  joinedload=['takes'])
else:
	shots = Shot.find(Shot.projectname=='hakkebakke',
	                  joinedload=['takes'])

project = shots[0].project
for i, shot in enumerate(shots):
	print '=' * 100
	print shot
	for y, take in enumerate(shot.takes):
		print '-' * 100
		print '%s (shot %i of %i - take %i of %i)' % (take.code, i+1, len(shots), y+1, len(shot.takes))
		args = {'projectname': project, 'refresh_thumbnail': None, 'commit': True}
		smscan.scan_platedir(take, five_k=False, **args)
		smscan.scan_platedir(take, five_k=True, print_nothing=True, **args)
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




q001:
FINISHED SCAN IN 495.13
               _path_banana calls: 2955 -  time:   0.044
 extract_filesystem_version calls: 2955 -  time:   0.314
      find_versions_on_disk calls: 2899 -  time:  92.542
     find_versions_on_disk2 calls: 2899 -  time:  39.699
           get_subdir_files calls: 2982 -  time:  52.843
              save_versions calls: 2890 -  time:  58.549
                  scan_shot calls: 983 -  time: 125.609
                 set_master calls: 2879 -  time:   0.448


FINISHED SCAN IN 158.988
               _path_banana calls: 110 time:   0.002
 extract_filesystem_version calls: 110 time:   0.026
      find_versions_on_disk calls: 110 time: 146.306
     find_versions_on_disk2 calls: 110 time:  79.425
           get_subdir_files calls: 113 time:  66.881
              save_versions calls: 109 time:   0.535
                  scan_shot calls:  29 time:  46.576
                 set_master calls: 109 time:   0.025

FINISHED SCAN IN 172.08
               _path_banana calls: 110 -  time:     0.0
 extract_filesystem_version calls: 110 -  time:   0.025
      find_versions_on_disk calls: 110 -  time: 157.998
     find_versions_on_disk2 calls: 110 -  time:  84.143
           get_subdir_files calls: 113 -  time:  73.855
              save_versions calls: 109 -  time:   0.532
                  scan_shot calls:  29 -  time:  51.019
                 set_master calls: 109 -  time:   0.027

FINISHED SCAN IN 167.299
               _path_banana calls: 110 -  time:   0.003
 extract_filesystem_version calls: 110 -  time:   0.023
      find_versions_on_disk calls: 110 -  time: 154.259
     find_versions_on_disk2 calls: 110 -  time:  82.324
           get_subdir_files calls: 113 -  time:  71.935
              save_versions calls: 109 -  time:   0.494
                  scan_shot calls:  29 -  time:   47.45
                 set_master calls: 109 -  time:   0.027



REFACTORED:

FINISHED SCAN IN 15.714
               _path_banana calls: 110 -  time:   0.001
 extract_filesystem_version calls: 110 -  time:   0.007
      find_versions_on_disk calls: 110 -  time:   4.539
     find_versions_on_disk2 calls: 110 -  time:   1.627
           get_subdir_files calls: 113 -  time:   2.912
              save_versions calls: 109 -  time:   0.601
                  scan_shot calls:  29 -  time:   4.006
                 set_master calls: 109 -  time:    0.02


"""