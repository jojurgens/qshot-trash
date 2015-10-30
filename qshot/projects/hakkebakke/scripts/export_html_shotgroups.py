import datetime, sys
print sys.executable
from qshot import Path
from qshot.api.db import execute
from qshot.sql.model import Shot

def shotstr(shot):
    #return '<b>%s</b></td><td valign=top>%s</td><td valign=top>%s' % (shot.code,shot.title,shot.seconds)
    return '<b>%s</b> - %s <font color=grey> (%s)</font>' % (shot.code,shot.title,shot.seconds)

if __name__=='__main__':
    #SHOTS = execute("SELECT _thumbnail,code,shotgroup_id FROM Shot "
    #               " WHERE projectname='hakkebakke' AND retired=0 AND shotgroup_id IS NOT NULL")
    SHOTS = Shot.find(Shot.projectname=='hakkebakke', 
                      joinedload=['assets'])
    setnames = [x['code'] for x in execute("SELECT code FROM Asset "
                                           "WHERE projectname='hakkebakke' AND retired=0 AND type='set' "
                                           "ORDER BY code")]

    setgroups = {'None': {}}
    single_shots = {'None':[]}
    for s in SHOTS:
        sett = [x for x in s.assets if x.type.lower()=='set']
        if sett:
            setgroups.setdefault(sett[0].code, {})
            single_shots.setdefault(sett[0].code, [])
            setgroup = setgroups[sett[0].code]
            singlegroup = single_shots[sett[0].code]
        else:
            setgroup = setgroups['None']
            singlegroup = single_shots['None']

        setgroup.setdefault(s['shotgroup_id'], [[], None, None])
        if s['shotgroup_id']:
            setgroup[s['shotgroup_id']][0].append(shotstr(s))
            if not setgroup[s['shotgroup_id']][1]:
                setgroup[s['shotgroup_id']][1] = s['_thumbnail']  
        else:
            singlegroup.append([shotstr(s), s['_thumbnail']])
        
    TABLE = ['']
    for setname in setnames:
        setgroup = setgroups.get(setname)
        singlegroup = single_shots.get(setname)
        if not setgroup and not singlegroup:
            continue
        TABLE.append('<h2>%s</h2>' % setname)
        TABLE.append('<table style="font-size:11pt">')
        if setgroup:
            for shotgroup_id, shotgroup in setgroup.items():
                if shotgroup_id:
                    shotnames = '<br>'.join(sorted(shotgroup[0]))
                    thumb = eval(shotgroup[1])
                    TABLE.append(('<tr><td valign=top><img src="file://%s"><br></td>'
                                  '<td valign=top>%s</td><tr>') % (thumb['thumbnail_path']%240,
                                                        shotnames))
                    # TABLE.append('</table>')

            
        if single_shots[setname]:
            #TABLE.append('<table>')
            for code, thumb in single_shots[setname]:
                thumb = eval(thumb)
                TABLE.append(('<tr><td><img src="file://%s"><br></td>'
                              '<td valign=top>%s</td><tr>') % (thumb['thumbnail_path']%240,
                                                               code))
        TABLE.append('</table>')

        TABLE.append('<P style="page-break-before: always">')

    HTML = """<html xmlns="http://www.w3.org/1999/xhtml">
<head>
</head>
<body style="font-family: Arial, Verdana, sans-serif; background-color:white">
%s
</body></html>""" %  '\n'.join(TABLE)

    Path(Path(__file__).parent, 'shotgroups.html').write(HTML).startfile()
    print 'Done'
    