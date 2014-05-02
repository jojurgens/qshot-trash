import os
from distutils.version import LooseVersion

def get_version(path):
	if os.path.exists(path):
		FILE = open(path, 'r')
		version = FILE.readline()
		FILE.close()
		return version, path

# where to look for things and stuff
locations = (
    'C:/qvisten_pipeline/qshot/version.txt',
    'S:/pipeline/qscripts/qshot/version.txt',
    r'S:\pipeline\qscripts\qscripts_current\qscripts\packages\qshot\qshot_2_2\version.txt',
)
versions = map(get_version, locations)
versions = sorted(versions, key=lambda x: LooseVersion(x[0]))

#os.startfile(os.path.dirname(versions[-1])+'/qshot/MAIN.pyw')
for v in versions: print v

assert sorted([('1.2a','xx'),
               ('1.1','xx'),
               ('1.1.1','xx'),
               ('1.1.2','xx'),
               ('1.1.1a','xx'),
               ('1.2','xx')], key=lambda x: LooseVersion(x[0])) \
               == [('1.1', 'xx'),
                   ('1.1.1', 'xx'),
                   ('1.1.1a', 'xx'),
                   ('1.1.2', 'xx'),
                   ('1.2', 'xx'),
                   ('1.2a', 'xx')]