from qshot.gui.thumbnail.thumbnail import save_thumbnail
from qshot.sql.model import Asset, Project
from qshot import Path
KNUTSEN = Project.find_one(Project.code=='solan2_animatic')

ROOT = 'N:/solan2_animatic/asset/char'
##from qshot.lib.qpath import Path
##ASSETS = []
##for ass in Path(ROOT).files(['*.ma','*.mb']):
##	name = ass.stem.replace('_ref','')
##	ASSETS.append(['char', name, ass])
##
##for type, name, path in ASSETS:
##	ass = Asset(
##		code = name,
##	    type = type,
##	    project = KNUTSEN,
##		path_root = ROOT,
##		path_ref = path.replace('\\','/'))
##	Asset.session.add(ass)
##	prinxt ass
##Asset.commit()

##for type, name, path in ASSETS:
##	name = name.replace('_ref','')
##	ass = Asset(
##		code = name,
##	    type = 'prop',
##	    project = KNUTSEN,
##		path_root = ROOT,
##		path_ref = path.replace('\\','/'))
##	Asset.session.add(ass)
##	prinxt ass
##
##Asset.commit()
from qshot.qt import QtGui
app = QtGui.QApplication([])

ASSETS = Asset.find(Asset.project==KNUTSEN)
for ass in ASSETS:
	if '/' in ass.code:
		ass.code = Path(ass.code).stem.replace('_ref','')
	thumb = Path(u"N:/solan2_animatic/asset/%s/.config/thumbnails/%s.png"%(ass.type, ass.code))
	if thumb.exists():
		print thumb
		save_thumbnail(None, 'Asset', 'knutsen', ass.id, thumb, 'square', ENTITY=ass)
ass.commit()

assert 1
