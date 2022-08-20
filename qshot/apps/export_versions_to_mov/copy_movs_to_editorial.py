from __future__ import print_function

import sys
from qshot.qsix import raw_input
sys.path.insert(1, r'C:\qvisten_pipeline\qshot\qshot-master')
from qshot import Path
from qshot.api import find
import qshot.projectpaths.version_path as vp

if __name__=='__main__':
    projectname = sys.argv[1]
    for step in ('layout', 'anim', 'block', 'comp'):
        versions = find('Version', [['step','is',step],
                                    ['projectname', 'is', projectname],
                                    ['status','is_not', ('purge', 'purged')]])

        movs = {}
        for v in versions:
            mov = vp.movie_path(v, 'dnxhd')
            movs.setdefault(v.shotname, [])
            movs[v.shotname].append([v, mov])
        print('%s: Checking %i versions/movs' % (step.upper(), len(movs)))

        for shotname in sorted(movs.keys()):
            version, mov = (movs[shotname][-1][0],
                            Path(movs[shotname][-1][1]))
            if not mov.exists():
                if 'q40' not in shotname and 'q41' not in shotname:
                    print('Missing %s' % mov)
            else:
                dest = Path(r'N:\heltsuper\feature\editorial\shots-publish'
                                r'\{version[seqname]}\{step}\{shotname}_{step}.mov'
                                .format(**locals()))
                use_block = False
                if step=='block':
                    # Copy block as anim mov if no anim mov exists
                    dest = Path(dest.replace('block', 'anim'))
                    print('No anim mov exists for %s - using block (%s)' % (version.shotname, mov.name))
                if not dest.exists() or mov.newer(dest):
                    print('Copy %s > %s' % (mov.name, dest))
                    if step=='block':
                        print('   No anim mov exists for %s - using block (%s)' % (version.shotname, mov.name))

                    mov.copy(dest, verbosity=0, overwrite_older=True)

        raw_input('Done. You can close this window now')
