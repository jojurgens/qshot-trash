import sys
from _scandir.scandir import walk

def flatten(walked, win32):#, to_path=True, dirs=True, files=True):
    flattened = []
    for root, dirs, files in walked:
        for f in files:
            if win32:
                flattened.append('%s\\%s' % (root, f.name))
            else:
                flattened.append('%s\\%s' % (root, f))
    return flattened

WIN32 = True
def test():
    #for entry in scandir(r'C:\qvisten_pipeline\qshot-dev'):
    #    print entry
    import os
    import time
##    tm = time.time()
##    wlak1 = []
##    def walkcall(*x):
##        print x
##    for wentry in os.walk(r'C:\QVISTEN\solan2\footage', walkcall, None):
##        #print wentry
##        wlak1.append(wentry)
##    print 'OLD WALK', round(time.time()-tm, 3)

    tm = time.time()
    walked = []
    IMSEQS, VERSIONS = [],[]
    #import qshot.entities.version.scan_folders5 as scan

    #import qshot.lib.qpath.imseq2 as qpath_imseq
    times = []
    count = 0
    if len(sys.argv) == 2:
        treedir = sys.argv[1]
    else:
        treedir = r'D:\feature\vbf_pilot'
    
    print 'Scanning ',treedir
    for i in [1]:
        tm = time.time()
        for rootdir, subdirs, files in walk(treedir, win32=WIN32):
            #filelist = flatten(rootdir, subdirs, files)
            #print len(files),'-',rootdir
            #walked.append((rootdir, subdirs, files))
            count += len(files)
            if count and count % 5000 == 0:
                print '    Scanned %i files in %s sec' % (count, round(time.time()-tm, 3))
        #print 'walked:',round(time.time()-tm, 3)
        tm = time.time()-tm
        print 'Scanned %i files in %s sec' % (count, round(tm, 3))
        print 'Average: %s files per sec' % round(float(count) / tm, 3)
        times.append(tm)

"""

19 000 files
server: 2000 files/sec
server cached: 60 000 files/sec

network: 1200 files/sec
network cached: 3-6000 files/sec


D:\feature\vbf_pilot 
  coldcall 2000 files /sec
  cached 60 000 files/sec
N:\vbf_pilot 
  coldcall 1200 files /sec
  cached   3500, 4000, 6400 files /sec

Scanning  N:\Odd\footage\q009.0\shots NETWORK
Scanned 45606 files in 4.47 sec
Average: 10202.684 files per sec

"""
    #print 'Average', sum(times) / len(times)
##    """
##    walked: 5.245
##    Average 5.24499988556
##    stat: 41.102
##    """
##
##    files = flatten(walked, WIN32)
##    tm = time.time()
##    for f in files:
##        os.stat(f)
##    print 'stat:', round(time.time()-tm, 3)
##        #print wentry
####    imseqs = qpath_imseq.extract_sequences(walked,
####                                           minimum_length=6,
####                                           get_size = False,
####                                           get_date = False,
####                                           exclude_filetypes=None)
######        if imseqs:
######            version = scan.extract_filesystem_version(imseqs)
######            if version:
######                VERSIONS.append(version)
####
####    print 'NEW WALK', round(time.time()-tm, 3)
####    files = flatten(wlak2)
######    print len(wlak1), len(files)
######    wentry
####    files

if __name__=='__main__':
    test()