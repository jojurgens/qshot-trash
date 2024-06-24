import sys
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')

from qshot.sql.model import Version
from qshot.apps.scan_versions.helpers import get_version_names_2023
from qshot.lib.qtemplates.resolve.helpers import expand_basepath

def fix_stupid_versionnames():
	#versions = Version.find(Version.id.in_([298627, 298628, 297849, 298629, 298630, 297844, 298631, 298632, 297856, 298633, 298634, 297857, 298635, 298636, 297846, 298637, 297889, 298638, 297893, 298639, 297845, 298640, 298641, 297847, 298642, 298643, 297861, 297896, 298655, 297863, 297864, 297920, 298620, 298621, 297921, 298622, 297902, 298623, 297881, 298624, 298625, 297848, 298626, 297888]))
	versions = Version.find(
		Version.projectname.in_(['sabeltann2', 'fullgass']),
		Version.step!='animatic',
		Version.code.notlike('%v0%'),
		order_by=['project_id', 'code']
		#Version.id.in_([298666])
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
		except:
			FUCK.append(v.code)
			continue
		if code != v.code:
			print(v.code, ':>>', code)
			#code, name, layer = get_version_names_2023(path)
			v.code = code
	##	if name!=v.name:
	##		print(v.name, ':', name)
	##		v.name = name

	Version.commit()