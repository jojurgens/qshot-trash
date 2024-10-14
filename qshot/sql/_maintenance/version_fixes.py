import sys
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')

from qshot.sql.model import Version
from qshot.apps.scan_versions.helpers import get_version_names_2023
from qshot.lib.qtemplates.resolve.helpers import expand_basepath

def fix_stupid_versionnames():
	#versions = Version.find(Version.id.in_([298627, 298628, 297849, 298629, 298630, 297844, 298631, 298632, 297856, 298633, 298634, 297857, 298635, 298636, 297846, 298637, 297889, 298638, 297893, 298639, 297845, 298640, 298641, 297847, 298642, 298643, 297861, 297896, 298655, 297863, 297864, 297920, 298620, 298621, 297921, 298622, 297902, 298623, 297881, 298624, 298625, 297848, 298626, 297888]))
	versions = Version.find(
		Version.projectname.in_(['sabeltann2', 'fullgass']),
		#Version.id.in_([310005, 310009]),
		Version.step != 'animatic',
		#Version.code.notlike('%v0%'),
		order_by=['project_id', 'step', 'code'],
	)

	FUCK = []
	LATEST = []
	for v in versions:
	##	if 'main' in v.code:
	##		continue
		if 'latest' in v.path_base:
			LATEST.append(v.code)
			continue
		try:
			path = expand_basepath(v.project.path_root, v.path_base)
			code, name, layer = get_version_names_2023(path)
			code = code
		except Exception as err:
			FUCK.append((v.code, repr(err)))
			try:
				# again. with more feeling. Set breakpoint here
				code, name, layer = get_version_names_2023(path)
			except:
				pass
			continue

		if code != v.code:
			print('code', v.code, ':>>', code)
			v.code = code

		if name != v.name:
			print('name', v.name, ':', name)
			v.name = name

	Version.commit()
	for err in FUCK:
		print(err[0], err[1])

def fix_version_length():
	versions = Version.find(
		Version.projectname.in_(['sabeltann2', 'fullgass']),
		Version.length == None,
		order_by=['project_id', 'step', 'code'],
	)
	changes = []
	for v in versions:
		current_length = v.length
		v._set_duration()
		if v.length != current_length:
			changes.append([v.code, current_length, v.length])
			print('Change {v[projectname]}/{v[code]} from {current_length} to {v[length]}'.format(**locals()))

	Version.commit()

if __name__=='__main__':
	fix_stupid_versionnames()
	fix_version_length()
