from qshot import Path
paths = r'''N:\knutsen\asset\char\baby\baby.mb
N:\knutsen\asset\char\baby\thumbnail.jpg
N:\knutsen\asset\char\baby\design\APPROVED_amada.jpg
N:\knutsen\asset\char\baby\design\work_olve\baby.jpg
N:\knutsen\asset\char\baby\sculpt\baby_sculpt_v01.ztl
N:\knutsen\asset\char\baby\sculpt\dev\baby_sculpt_v01.ztl
N:\knutsen\asset\char\baby\sculpt\dev\baby_sculpt_v02.ztl
N:\knutsen\asset\char\baby\model\baby_model.mb
N:\knutsen\asset\char\baby\model\dev\baby_model.ma
N:\knutsen\asset\char\baby\model\dev\temp_martina\baby_model_v01.ma
N:\knutsen\asset\char\baby\model\dev\temp_martina\baby_model_v01.ma
N:\knutsen\asset\char\baby\shapes\dev\baby_shapes.ma
N:\knutsen\asset\char\baby\model\dev\baby_shapes.ma
N:\knutsen\asset\char\baby\rig\baby_rig.mb
N:\knutsen\asset\char\baby\rig\dev\baby_rig.ma
N:\knutsen\asset\char\baby\rig\dev\temp_frode\baby_rig_v01.ma
N:\knutsen\asset\char\baby\rig\dev\temp_frode\baby_rig_v01.ma
N:\knutsen\asset\char\baby\texture\dev\baby_texture.mari
N:\knutsen\asset\char\baby\texture\face.iff
N:\knutsen\asset\char\baby\texture\eyes.iff
N:\knutsen\asset\char\baby\output\baby_v01_sculpt_stills\face.jpeg
N:\knutsen\asset\char\baby\output\baby_v01_sculpt_stills\body.jpeg
N:\knutsen\asset\char\baby\output\baby_v02_sculpt_turnaround\baby_v02_sculpt_turnaround.0001.jpeg
N:\knutsen\asset\char\baby\output\baby_v03_sculpt_turnaround\baby_v03_sculpt_turnaround.0001.jpeg
N:\knutsen\asset\char\baby\output\baby_v04_model_turnaround\baby_v04_model_turnaround.0001.jpeg
N:\knutsen\asset\char\baby\output\baby_v05_look_turnaround\baby_v05_look_turnaround.0001.jpeg
N:\knutsen\asset\char\baby\output\eyes.iff
'''
paths = [p.strip() for p in paths.split('\n') if p]
paths = map(Path, paths)
for p in paths:
	Path(p).write('')
