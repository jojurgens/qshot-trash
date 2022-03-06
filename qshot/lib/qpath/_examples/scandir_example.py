from __future__ import print_function, division
import sys
sys.path.insert(0, '../../')
from qpath import Path, scandir, scandir_walk



WIN32 = True
def test():
    import os
    import time

    if len(sys.argv) == 2:
        treedir = sys.argv[1]
    else:
        #import qshot
        treedir = r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV' # qshot.PACKAGE_ROOT

    # Boring old os.walk
    tm = time.time()
    walk1, count1 = [], 0
    for root, dirs, files in os.walk(treedir, topdown=False):
        count1 += len(files)
        for f in files:
            walk1.append(os.path.join(root, f))
    walktime1 = time.time()-tm

    # Funky new scandir
    tm = time.time()
    walk2, count2 = [], 0
    for rootdir, subdirs, files in scandir_walk(treedir, win32=WIN32):
        count2 += len(files)
        for f in files:
            walk2.append(f.path)
    walktime2 = time.time()-tm

    print('os.walk:   {0}/{1} files in {2:.1f} sec'.format(count1, len(walk1), walktime1))
    print('Average:   %i files per sec' % (count1 // walktime1))

    print('\nscanwalk: {0}/{1} files in {2:.1f} sec'.format(count2, len(walk2), walktime2))
    print('Average:    %i files per sec' % (count2 // walktime2))

    ## # Funky new scandir
    ## tm = time.time()
    ## walk3 = [f for f in scandir(treedir)]
    ## count3 = len(walk3)
    ## walktime3 = time.time()-tm
    ## print('\nscandir: {0}/{1} files in {2:.1f} sec'.format(count3, len(walk3), walktime2))
    ## print('Average:    %i files per sec' % (count3 // walktime3))


if __name__=='__main__':
    test()