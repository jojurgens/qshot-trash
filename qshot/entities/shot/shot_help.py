import re
COLUMNS = dict(
    dialogue_english ="""
    The shots dialogue. This is extracted from the Dragon xsheet""",

    sched_unit =  """
    The unit that the shot is supposed to be shot in. This is set 
    by Hugo in the TinyBoard Schedule editor""",

    sched_date = """
    The date that the shot is supposed to start shooting. 
    This is set by Hugo in the Schedule editor. 
    This may be different from the <i>Shoot Started</i>, 
    which is set automatically when the first frame is taken""",

    shoot_week = """
    The date that the shot is supposed to start shooting. 
    This is set by Hugo in the Schedule editor. 
    This may be different from the <i>Shoot Started</i>,  
    which is set automatically when the first frame is taken""",

    comp_week = """
    The week that the comp was finished. This must be set manually""",
    
    shoot_started = """
    The time the <b>first</b> frame was taken on the shot. 
    This is set automatically by Qshot, and should not be confused 
    with <i>Scheduled Start</i>, which is set by Hugo""",
    
    shoot_finished = """
    The time the <b>last</b> frame was taken the shot.""",

    version_latest = """
    The most recent playblast/render of the shot, depending on what 
    is set in the Playback Step menu. This decides which version is loaded in Rv.
    If a specific step is selected, this column will display the newest version 
    for that step.  If playback is set to Date, Qshot will simply load the 
    most recent version, no matter which step. If it is set to Step, Qshot will 
    use the highest step for which a version exists, even if newer version exist
    for lower steps""",

    cut_duration = """The length of the shot in frames, excluding handles. 
		                     This is set automatically whenever Cut In/Out is changed""",

    seconds = """
    The length of the shot in seconds (at 24 fps), excluding handles. 
    This is set automatically whenever Cut In/Out is changed""",

    cut_in = """
    The in point of the shot. On 3d productions that use the Camera Sequencer in Maya, 
    this is the same as the frame numbers in the Maya timeline. The first shot in each 
    sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0""",

    cut_out = """ 
    The out point of the shot. On 3d productions that use the Camera Sequencer in Maya, 
    this is the same as the frame numbers in the Maya timeline.""",

    edit_in = """
    The in point of the shot, relative to the whole sequence. 
    On 3d productions that use the Camera Sequencer in Maya, 
    this is the same as the frame numbers in the Sequencer timeline. The first shot in each 
    sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0""",

    edit_out = """
    The out point of the shot, relative to the whole sequence. 
    On 3d productions that use the Camera Sequencer in Maya, 
    this is the same as the frame numbers in the Sequencer timeline."""
)

for k, v in COLUMNS.items():
	if v.startswith('\n'):
		v = v[1:]
	v = '\n'.join([x.strip() for x in v.split('\n')])
	v = v.replace('\t', ' ')
	COLUMNS[k] = re.sub(' +',' ', v)

if __name__=='__main__':
	for k, v in COLUMNS.items():
		print k
		print v
		print '-'*80
		
	