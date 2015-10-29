import qshot.sql.model as m
from qshot import Path
import datetime

##ALL = []
##THUMBS = {'Asset':{'total':0},
##          'Shot':{'total':0},
##          'Assetfile':{'total':0},
##          'Take':{'total':0},
##          'Sequence':{'total':0},
##          'Version':{'total':0}}
##for key, table in (('Asset',m.Asset), ('Assetfile',m.Assetfile),
##                   ('Sequence',m.Sequence), ('Shot',m.Shot),
##                   ('Take',m.Take), ('Version',m.Version)):
##	entities = table.find(table._thumbnail != None)
##	for e in entities:
##		THUMBS[key].setdefault(e.projectname, {})
##		THUMBS[key][e.projectname][(e.code, e.id)] = eval(e._thumbnail)
##		THUMBS[key]['total'] +=1
##		ALL.append((key, e.id, THUMBS))
## DetTHUMBS


records = m.Assetfile.find(m.Assetfile.projectname=='odd')
thumbnails = {}
for rec in records:
    thumbnails[rec.id] = rec.thumbnail


for rec in records:
    # look for old cache
    old_dir = Path('S:/pipeline/qshot_storage/attachments/%s/%i' % ('Assetfile',rec.id))
    new_dir = Path('S:/pipeline/qshot_storage2/attachments/%s/%s/%i' % ('odd', 'Assetfile',rec.id))
    if old_dir.exists():# and not new_dir.exists():
        files = [x for x in old_dir.files() if 'Thumbs.db' not in x]
        if len(files)>1:
            old_dir.startfile()#.copy_to(old_dir)
        for f in files:
            f.copy_to(new_dir)
        if '/qshot_storage/' in rec.path:
            rec.path = Path(new_dir, Path(rec.path).name)  
            print rec.path
        elif '/qshot_storage2/' not in rec.path:
            rec.path
        #rec.thumbnail['cache_dir'] = new_dir.str
        #rec._thumbnail = str(rec.thumbnail)
m.Assetfile.commit()