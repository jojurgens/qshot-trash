import os
from distutils.version import LooseVersion



# where to look for things and stuff
LOCATIONS = [
        'C:\qvisten_pipeline\qshot',
        r'S:\pipeline\qscripts\{qscripts_root}\qscripts\packages\qshot\qshot_2_2']

qscripts_root = 'qscripts_current'
if 'beta' in __file__.lower():
	qscripts_root = 'qscripts_beta'
elif 'jj2' in __file__:
	qscripts_root = 'qscripts_jj2'

def get_versions(qscripts_root=qscripts_root, return_all=False):
	def get_version(path):
		path = path.replace('\\','/')
		if not path.endswith('/'):
			path += '/'
		if os.path.exists(path):
			FILE = open(path+'version.txt', 'r')
			version = FILE.readline().strip()
			FILE.close()
			return version, path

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
		startfile = (local_version[0]+'/qshot/MAIN.pyw')
	else:
		startfile = (versions_by_num[highest_version][0]+'/qshot/MAIN.pyw')

	if return_all:
		loc = locals().copy()
		for k in ('i','x','loc','v','return_all','get_version'):
			loc.pop(k, None)
		return loc
	else:
		return startfile


def launch(qscripts_root=qscripts_root):
	version = get_versions(qscripts_root)
	os.startfile(version)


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
	
	
"""
if __name__=='__main__':
    qshotdir = os.path.dirname(__file__)
    paths = [p.strip() for p in os.getenv('PYTHONPATH').split(';') if 'qshot' not in p and p.strip()]
    paths.insert(0, qshotdir)
    os.system('setx PYTHONPATH %s' % ';'.join(paths))
    os.startfile(qshotdir + '\\qshot\\main.pyw')
"""