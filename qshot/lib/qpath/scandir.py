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

    import qshot.lib.qpath.imseq2 as qpath_imseq
    times = []
    for i in [1]:
        tm = time.time()
        for rootdir, subdirs, files in walk(r'N:\Odd\footage\q009.0\shots', win32=WIN32):
            #filelist = flatten(rootdir, subdirs, files)
            #print len(files),'-',rootdir
            walked.append((rootdir, subdirs, files))
        print 'walked:',round(time.time()-tm, 3)
        times.append(time.time()-tm)
    print 'Average', sum(times) / len(times)
    """
    walked: 5.245
    Average 5.24499988556
    stat: 41.102
    """

    files = flatten(walked, WIN32)
    tm = time.time()
    for f in files:
        os.stat(f)
    print 'stat:', round(time.time()-tm, 3)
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