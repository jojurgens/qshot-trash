from qshot.lib.edl.EDL import EditList

from qshot.sql.helpers import execute
SHOTS = execute("SELECT code from Shot where projectname='solan2' and retired=0")
SHOTS = [s['code'] for s in SHOTS]

def find_dupes(cuts):
    names = {}
    for c in cuts:
        code = c.clip_name[:13]
        names.setdefault(code, [])
        names[code].append(c)
    for c in sorted(names.keys()):
        if len(names[c])>1:
            print c

def find_orphans_in_edit(cuts):
    for c in cuts:
        code = c.clip_name[:13]
        if code not in SHOTS:
            print code

def find_orphans_in_qshot(cuts):
    cutnames = [c.clip_name[:13] for c in cuts]
    for s in SHOTS:
        if s.startswith('q20') or s.startswith('q666'):
            continue
        if s not in cutnames:
            print s

if __name__=='__main__':

    cuts = EditList(r'C:\qvisten\solan2\editorial\publish\edl_movie\2015_03_03_solan2_animaticLeft.edl')

    check_dupes = True
    check_edit_orphans = True
    check_qshot_orphans = False
    if check_dupes:
        print 'DUPLICATE SHOTS:'
        find_dupes(cuts)

    if check_edit_orphans:
        print '-'*80
        print 'ONLY IN EDIT:'
        find_orphans_in_edit(cuts)

    if check_qshot_orphans:
        print '-'*80
        print 'ONLY IN QSHOT:'
        find_orphans_in_qshot(cuts)
##cuts = cuts.split('\n')
##SHOTS = Shot.find_by(projectname='solan2')
##
##misss = []
##for s in SHOTS:
##   if s['code'].startswith('q20'):
##      continue
##   if s['code'].startswith('q666'):
##      continue
##   if s['code'] not in cuts:
##      if s.tagstr:
##         s.tagstr += '#Removed?'
##      else:
##         s.tagstr = 'Removed?'
##      misss.append(s['code'])
##
##for s in sorted(misss):
##   print s
##
##Shot.commit()
##s