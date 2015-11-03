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

def move_assetfile_attachments(projectname):
    records = m.Assetfile.find(m.Assetfile.projectname==projectname) # NOT IN 'odd','hakkebakke','knutsen'
    thumbnails = {}
    for rec in records:
        thumbnails[rec.id] = rec.thumbnail
    
    changed = []
    for rec in records:
        # look for old cache
        old_dir = Path('S:/pipeline/qshot_storage/attachments/%s/%i' % ('Assetfile',rec.id))
        new_dir = Path('S:/pipeline/qshot_storage2/attachments/%s/%s/%i' % (projectname, 'Assetfile',rec.id))
        if old_dir.exists():# and not new_dir.exists():
            files = [x for x in old_dir.files() if 'Thumbs.db' not in x]
##            if len(files)>1:
##                if not all([x.stem == files[0].stem]):
##                    print [f for f in files if f.name != Path(rec.path).name]
##                    old_dir.startfile()#.copy_to(old_dir)
##                    old_dir
            for f in files:
                f.copy_to(new_dir)
    
            if '/qshot_storage/' in rec.path:
                rec.path = Path(new_dir, Path(rec.path).name)  
                print rec.path
                changed.append(rec)
            elif '/qshot_storage2/' not in rec.path:
                rec.path # probably too big


    if changed:
        m.Assetfile.commit()

if __name__=='__main__':    
    move_assetfile_attachments('knutsen')