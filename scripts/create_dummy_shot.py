from qshot.sql.model import Project, Sequence, Shot#, Version
from qshot.api.version import create_version, add_movie_to_version
from qshot.entities.version import mediainfo

PROJECTNAME = 'kutoppen3'
SEQNAME = 'q003.2'
SHOTNAME = SEQNAME + '_s000.0'

MOV = r'N:\kutoppen3\feat'+r'ture\editorial\qshot_import\animatic01\Temp_ref\q003.2_Q-ref_h264.mov'

if __name__=='__main__':
    project = Project.find_one(Project.code==PROJECTNAME)
    seq = Sequence.find(Sequence.projectname==PROJECTNAME,
                        Sequence.code==SEQNAME)
    if seq:
        seq = seq[0]
    else:
        seq = Sequence(code=SEQNAME, project=project)
        seq.add_to_session()

    shot = Shot.find(Shot.projectname==PROJECTNAME,
                     Shot.code==SHOTNAME)
    if shot:
        shot = shot[0]
    else:
        shot = Shot(code=SHOTNAME,
                    sequence=seq,
                    project=project)

    version = create_version(
        project = project,
        shot = shot,
        step = 'animatic',
        source_in = 0,
        source_out = 0,
        filepath = MOV
    )
    info = mediainfo.set_version_info(version, MOV)
    version.source_out = info.frames
    shot.cut_in = shot.edit_in = 0
    shot.cut_out = shot.edit_out = info.frames
    shot.commit()
##add_movie_to_version(version, MOV)



