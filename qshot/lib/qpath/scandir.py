from __future__ import print_function, absolute_import, division
import sys
try:
    from ._scandir.scandir import walk
except:
    from qshot.lib.qpath._scandir.scandir import walk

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
    import os
    import time

    tm = time.time()
    walked = []
    IMSEQS, VERSIONS = [],[]
    times = []
    count = 0
    if len(sys.argv) == 2:
        treedir = sys.argv[1]
    else:
        treedir = r'C:\qvisten_pipeline\qshot'

    print('Scanning %s' % treedir)
    for i in [1]:
        tm = time.time()
        for rootdir, subdirs, files in walk(treedir, win32=WIN32):
            count += len(files)
            if count and count % 5000 == 0:
                print('    Scanned %i files in %s sec' % (count, round(time.time()-tm, 3)))
        tm = time.time()-tm
        print('Scanned %i files in %s sec' % (count, round(tm, 3)))
        print('Average: %s files per sec' % round(count / tm, 3))
        times.append(tm)

if __name__=='__main__':
    test()