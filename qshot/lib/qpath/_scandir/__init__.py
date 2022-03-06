##def flatten(walked, win32):#, to_path=True, dirs=True, files=True):
##    flattened = []
##    for root, dirs, files in walked:
##        for f in files:
##            if win32:
##                flattened.append('%s\\%s' % (root, f.name))
##            else:
##                flattened.append('%s\\%s' % (root, f))
##    return flattened