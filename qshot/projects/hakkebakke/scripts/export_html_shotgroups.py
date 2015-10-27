import datetime, sys
print sys.executable
from qshot import Path
from qshot.sql.model import Shot

if __name__=='__main__':
    #SHOTS = execute("SELECT _thumbnail,code,shotgroup_id FROM Shot "
    #               " WHERE projectname='hakkebakke' AND retired=0 AND shotgroup_id IS NOT NULL")
    SHOTS = Shot.find(Shot.projectname=='hakkebakke', 
                      Shot.shotgroup_id != None,
                      joinedload=['assets'])
    setgroups = {'None': {}}
    for s in SHOTS:
        sett = [x for x in s.assets if x.type.lower()=='set']
        if sett:
            setgroups.setdefault(sett[0].code, {})
            setgroup = setgroups[sett[0].code]
        else:
            setgroup = setgroups['None']

        setgroup.setdefault(s['shotgroup_id'], [[], None, None])
        setgroup[s['shotgroup_id']][0].append(s['code'])
        if not setgroup[s['shotgroup_id']][1]:
            setgroup[s['shotgroup_id']][1] = s['_thumbnail']    
        
    TABLE = ['']
    for setname, setgroup in setgroups.items():
        TABLE.append('<h2>%s</h2>\n<table>' % setname)
        for shotgroup in setgroup.values():
            shotnames = '<br>'.join(sorted(shotgroup[0]))
            thumb = eval(shotgroup[1])
            TABLE.append(('<tr><td><img src="file://%s"><br></td>'
                          '<td valign=top>%s</td><tr>') % (thumb['thumbnail_path']%240,
                                                shotnames))    
        TABLE.append('</table>')
        TABLE.append('<P style="page-break-before: always">')
    Path(Path(__file__).parent, 'shotgroups.html').write('\n'.join(TABLE)).startfile()
    print 'Done'
    