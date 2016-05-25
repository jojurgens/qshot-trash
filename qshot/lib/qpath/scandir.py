from _scandir import scandir

def flatten(walked):#, to_path=True, dirs=True, files=True):
    flattened = []
    for root, dirs, files in walked:
        for f in files:
            flattened.append('%s\\%s' % (root, f))
    return flattened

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
    wlak2 = []
    IMSEQS, VERSIONS = [],[]
    import qshot.entities.version.scan_folders5 as scan
    import qshot.lib.qpath.imseq as qpath_imseq
    for wentry in walk(r'C:\QVISTEN\solan2\footage'):
        #print wentry
        wlak2.append(wentry)
        imseqs = qpath_imseq.extract_sequences(wentry,
                                               minimum_length=6,
                                               get_size=False,
                                               get_date=False,
                                               exclude_filetypes=None)
##        if imseqs:
##            version = scan.extract_filesystem_version(imseqs)
##            if version:
##                VERSIONS.append(version)

    print 'NEW WALK', round(time.time()-tm, 3)
    files = flatten(wlak2)
##    print len(wlak1), len(files)
##    wentry
##    files

if __name__=='__main__':
    test()