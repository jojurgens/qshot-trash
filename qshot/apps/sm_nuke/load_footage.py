import nuke
from qshot import Path
import qshot.api.find as api_find
import qshot.programs.dragon.paths as take_paths

def load_comp():
    filepath = nuke.root().knob('name').value()
    shotname = Path(filepath).name[:13]
    takes = api_find.fancyfind('Take', projectname='solan2', shotname=shotname)
    take = takes.data[0]
    anim_take = [t for t in takes.data if t['layer']=='anim1']

    paths  = take_paths.get_paths(**take) # sorted(paths.keys())
    plate_path = paths['plate_dir'] / paths['plate_name']

    ok = []
    qreads = dict((n['q_layer'].value(), n) for n in nuke.allNodes('qRead2'))
    for take in takes.data:
        paths  = take_paths.get_paths(**take) # sorted(paths.keys())
        qread = qreads[take['layer']]
        path = paths['plate_dir'] / paths['plate_name']
        ok.append('%s: %s\n(%s)' % (qread.name(), take['code'], path))
        print ok[-1]

        qread['file'].setValue(path.replace('%s','exr'))
        qread['proxy'].setValue(path.replace('%s','exr'))
        qread['first'].setValue(1)
        qread['last'].setValue(take['length_real'])
        paths['output_comp']
    nuke.root()['first_frame'].setValue(1)
    nuke.root()['last_frame'].setValue(anim_take[0]['length_real'])

    qWrite_master = [n for n in nuke.allNodes() if n.name()=='qWrite_master']
    qWrite_jpeg = [n for n in nuke.allNodes() if n.name()=='qWrite_jpeg']
    output = (paths['output_comp']%1)+'/'+shotname+'_comp_v001.####.'
    qWrite_master[0]['file'].setValue(output+'dpx')
    qWrite_jpeg[0]['file'].setValue(output+'jpeg')

    if ok:
        message = 'Loaded footage for %i take%s:\n\n' % (len(ok),['','s'][len(ok)>1])
        message += '\n\n'.join(ok)
    else:
        message = 'No takes found'
    nuke.message(message)