import qshot.lib.edl.EDL as edl
import qconfig.naming as naming
from qshot.sql.helpers import execute

def load(projectname, filters=None):
    cutlist = edl.EditList(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\conform\comp_Knutsen_q1q12_2015-03-26.edl")
    data = []

    shotnames = []
    for cut in cutlist: # cut = cutlist[0]
        if naming.is_shotname(cut.clip_name[:13]):
            cut.SHOTNAME = cut.clip_name[:13]
            cut.SEQNAME = cut.clip_name[:6]
            shotnames.append(cut.SHOTNAME)
        else:
            cut.SHOTNAME = 'None'
            cut.SEQNAME = 'None'

    shotnames_str = "'" + "', '".join(shotnames) + "'"
    shots = execute("SELECT id,code FROM Shot WHERE code in (%s) and projectname='knutsen'" % shotnames_str)
    #shot_ids = [x['id'] for x in shot_ids]

    import qshot.reader2 as read
    versions = read.add_master_version_to_shot(shots, inject=True, inject_thumbnail=True)
    shots = dict((x['code'], x) for x in shots)
    for cut in cutlist: # cut = cutlist[0]
        clipname = cut.clip_name
        shot = shots.get(cut.SHOTNAME, {})
        data.append({
            'id': cut.number,
            'thumbnail': shot.get('thumbnail'),
            '_thumbnail': shot.get('version_latest',{}).get('_thumbnail'),
            #'clip_name': '%04d - %s' % (cut.number, cut.clip_name),
            'code': '%04d - %s' % (cut.number, clipname),
            'entity_type': 'Cut',

            'seqname': cut.SEQNAME,
            'shotname': cut.SHOTNAME,
            'layer': 'None',
            'step': 'None',
            'version': 'None',

            'edit_in':  int(cut.edit_in),
            'edit_out': int(cut.edit_out),
            'edit_in_tc':  str(cut.edit_in),
            'edit_out_tc': str(cut.edit_out),
            'edit_source_in':  int(cut.source_in),
            'edit_source_out': int(cut.source_out),
            'edit_source_in_tc':  str(cut.source_in),
            'edit_source_out_tc': str(cut.source_out),
            'length_edit': cut.edit_length})

        if clipname.startswith('q'):
            data[-1].update({
                'step': clipname.split('_')[2],
                'version': clipname.split('_')[-1].split('.')[0]})

    #shotnames = [c['


    return data

