import os
from distutils.version import LooseVersion

def get_version(path):
	path = path.replace('\\','/')
	if not path.endswith('/'):
		path += '/'
	if os.path.exists(path):
		FILE = open(path+'version.txt', 'r')
		version = FILE.readline().strip()
		FILE.close()
		return version, path

# where to look for things and stuff
LOCATIONS = [
    'C:/qvisten_pipeline/qshot',
    'C:/XXXX   Users/joju/OneDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_2/',
    r'S:\pipeline\qscripts\{qscripts_root}\qscripts\packages\qshot\qshot_2_2',
]

qscripts_root = 'qscripts_current'
if 'beta' in __file__.lower():
	qscripts_root = 'qscripts_beta'
elif 'jj2' in __file__:
	qscripts_root = 'qscripts_jj2'


def launch(qscripts_root=qscripts_root):
	locations = LOCATIONS[:]
	for i, loc in enumerate(locations):
		if '{' in loc:
			locations[i] = loc.format(qscripts_root=qscripts_root)

	all_versions = map(get_version, locations)
	all_versions = [v for v in all_versions if v]
	all_versions = sorted(all_versions, key=lambda x: LooseVersion(x[0]))
	versions_by_num = {}
	for v in all_versions:
		versions_by_num.setdefault(v[0], [])
		versions_by_num[v[0]].append(v[1])
	highest_version = sorted(versions_by_num.keys())[-1]

	local_version = [x for x in versions_by_num[highest_version] \
		             if x.lower().startswith('c:')]

	if local_version:
		os.startfile(local_version[0]+'/qshot/MAIN.pyw')
	else:
		os.startfile(versions_by_num[highest_version][0]+'/qshot/MAIN.pyw')

	for v in all_versions: print v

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


if __name__=='__main__':
	launch()