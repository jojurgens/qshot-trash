import os
import qshot
from qshot import Path
_DMX = '\n'.join([('      <scen:channels light="0" showBadge="false" name="LIGHT" '
                   'locationX="0" locationY="0" expanded="false"/>')
                  for i in range(99)])
##
##      aspectMarkersShow="true"
##      aspectMask="2.39"
##      aspectMaskCrosshairs="false"
##      aspectMaskOpacity="0.87"
##      aspectMaskSafeVertical="3.2"
##      aspectMaskText="false"
##      fileVersion="4"
##      focusExposurePreviewOffset="- 3"
##      maskPushIn="0.025"
##      stereoExposureL="1"
##      stereoExposureR="1"
##      transformRotate="true"
##      videoCompressionLevel="88"
##      xmlns:scen="http://caliri.com/motion/scene"
##      xsheetPaperWidth="11"

XML = u"""\
<scen:scene
      aspectMarkersShow="true"
      aspectMask="2.39"
      aspectMaskCrosshairs="false"
      aspectMaskOpacity="0.87"
      aspectMaskSafeVertical="3.2"
      aspectMaskText="false"
      endFrame="[endFrame]"
      focusExposurePreviewOffset="- 3"
      maskPushIn="0.025"
      stereoExposureL="1"
      stereoExposureR="1"
      videoCompressionLevel="88"
      xmlns:scen="http://caliri.com/motion/scene"
      xsheetPaperWidth="11"
    >
  <scen:captureSource>Canon EOS 90D</scen:captureSource>
  <scen:videoSource>Canon EOS 90D</scen:videoSource>

  <scen:pass color="-13092808" name="X1" automatic="true" isoLocked="true">
    <scen:cameraSettings camera="Canon EOS 90D">
      <scen:setting value="00" property="Aperture"/>
      <scen:setting value="0&quot;6" property="Shutter Speed"/>
      <scen:setting value="160" property="ISO"/>
      <scen:setting value="Standard" property="Picture Style"/>
      <scen:setting value="RAW + Large Fine JPG" property="Image Quality"/>
      <scen:setting value="Tungsten" property="White Balance"/>
      <scen:setting value="Off" property="External Flash"/>
      <scen:setting value="0" property="Exposure Preview Offset"/>
    </scen:cameraSettings>
  </scen:pass>
  <scen:movieSettings>
    <scen:setting value="0&quot;6" property="Shutter Speed"/>
    <scen:setting value="160" property="ISO"/>
    <scen:setting value="Standard" property="Picture Style"/>
    <scen:setting value="Tungsten" property="White Balance"/>
    <scen:setting value="MP4 FHD 23.98P IPB" property="Format"/>
    <scen:setting value="Computer + Card" property="Record To"/>
    <scen:setting value="OFF" property="Audio"/>
  </scen:movieSettings>

   <scen:stereoSetup leftEyeDominant="true" underslung="false"/>
  <scen:dmx3Setup logicIn="" soundLevel="0" liveViewWidth="0" liveViewX="0" liveViewY="0" >
    <scen:programs name="Global">
{DMX}
    </scen:programs>
    <scen:programs bash="true" name="Bash">
{DMX}
    </scen:programs>
    <scen:programs exposure="0" parent="0" name="Program">
{DMX}
    </scen:programs>
  </scen:dmx3Setup>
  <scen:mocoSetup simpleProtocol="" descPort="" stereoPort="" flairPort="" stereoPort2="" stereoPort3="" stereoPort4="" simplePort="" kuperPort="" dmxPort="" gomoEnabled="false"/>
  <scen:xsheetColumn columnWidth="60" type="6" subType="0"/>
  <scen:xsheetColumn columnWidth="49" type="0" subType="0"/>
  <scen:xsheetColumn columnWidth="74" type="1" subType="0"/>
  <scen:xsheetColumn columnWidth="46" type="5" subType="1"/>
  <scen:xsheetColumn columnWidth="72" type="5" subType="2"/>
  <scen:xsheetColumn columnWidth="59" type="5" subType="3"/>
  <scen:xsheetColumn columnWidth="190" type="5" subType="0"/>
</scen:scene>""".format(DMX=_DMX)
XML = XML.replace('[','{').replace(']','}')


DESKTOP_INI_SCENE = '''\
[.ShellClassInfo]
IconFile=C:\Program Files (x86)\Common Files\DZED\Dragonframe\SceneFolder.ico
IconIndex=0
ConfirmFileOp=0'''

DESKTOP_INI_TAKE = '''\
[.ShellClassInfo]
IconFile=C:\Program Files (x86)\Common Files\DZED\Dragonframe\TakeFolder.ico
IconIndex=0
ConfirmFileOp=0'''

DESKTOP_INI_FRAME = '''\
[.ShellClassInfo]
IconFile=C:\Program Files (x86)\Common Files\DZED\Dragonframe\FramesFolder.ico
IconIndex=0
ConfirmFileOp=0'''

def xml_text(projectname, endFrame, shot_in, shot_out, soundFile, clipLength, microsecondOffset):
    """Builds the contents of a DragonFrame ``take.xml`` file."""
	# Not necessarily true on kardemomme:
    ## The following substitution strings are required:
    ##
    ## * endFrame (total length with handles)
    ## * shot_in
    ## * shot_out
    ## * soundFile
    ## * clipLength (audio length)

    args = locals().copy()
    if endFrame==-1:
        args['endFrame'] = 10
    return XML.format(**args)


def create_xsheet(projectname, xsheet_path,
                   is_xsheet = False,
                   audio_shot = '',
                   length_audio = 0,
                   pre_silence = 0,
                   shot_in = 1,
                   shot_out = 10,
                   take_out = 10,
                   fps = 24,
                   backup = False,
                   callback=None,
                   shot = None,
                   overwrite = False,
				   create_activity = False,
                   dry_run = False):

	if length_audio:
		length_audio_ms = int((length_audio / float(fps)) * 1000000)
		pre_silence_ms = int((pre_silence / float(fps)) * 1000000)
	else:
		length_audio_ms = 0
		pre_silence_ms = 0

	# cheap butt hack for audio
	if '%s' in audio_shot:
		audio_shot = audio_shot % 'Vo'

	# Backup any existing xsheet
	xsheet_path = Path(xsheet_path)
	backupfile = ''
	if xsheet_path.exists():
		if overwrite:
			if backup:
				backupfile = Path(xsheet_path.parent, '_xsheet_backup',
					              'take.xml_'+xsheet_path.modified().filename)
				if not backupfile.exists():
					xsheet_path.rename(backupfile)
		else:
			if callback:
				callback('warn', 'Already exists: %s' % xsheet_path.parent.name)
			return xsheet_path

	args = {
        'projectname': projectname,
        'endFrame'    : take_out,
        'clipLength'  : length_audio_ms,
        'shot_in'     : shot_in,
        'shot_out'    : shot_out,
        'soundFile'   : audio_shot,
        'microsecondOffset': pre_silence_ms
	}

	text = xml_text(**args)

	if not dry_run:
		# Create or overwrite the take.xml file
		xsheet_path.write(text)

	args.update({
	    'backupfile': backupfile,
	    'xml': text
	    })
	if callback:
		callback('info', 'Created %s' % xsheet_path.parent.name)
	##if not dry_run and shot:
	##	_create_xsheet_activity(shot, xsheet_path, args)
	return xsheet_path

def _create_xsheet_activity(shot, xsheet_path, data, commit=True):
	from qshot.sql.model import Activity
	shot.xsheet_created = xsheet_path.created().datetime

	lines = []
	for x in data['xml'].split('\n'):
		if '<scen:channels' not in x:
			lines.append(x)
	data['xml'] = 'u\n'.join(lines)

	name = 'Created Xsheet for %s/%s' % (shot.projectname, shot.code)
	data['xsheet_path'] = xsheet_path
	text = ('<b>shot in/out:</b> {shot_in}/{shot_out}</b> - <b>take end:</b> {endFrame} - <b>length:</b> {clipLength}<br>'
	        '{xsheet_path}').format(**data)

	data['qshot_environment'] = qshot.get_environment(sys_path=False)
	activity = 	Activity('Created Xsheet for %s/%s/%i' % (shot.projectname, shot.code, shot.id),
	                    name = 'Created Xsheet',
	                    project_id = shot.project_id,
	                    projectname = shot.projectname,
	                    shotname = shot.code,
	                    shot_id = shot.id,
	                    entity_code = shot.code,
	                    entity_type = 'Shot',
	                    entity_id = shot.id,
	                    text = xsheet_path,
	                    data = data)
	activity.add_to_session()
	if commit:
		shot.commit()
	return activity