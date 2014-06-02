XML = """\
<scen:scene
        aspectMask="1.85"
        stereoExposureR="1"
        aspectMaskShow="true"
        tvOverlayTitleSafe="false"
        videoCompressionLevel="100"
        gridVerticalSections="5"
        aspectMaskOpacity="0.25"
        tvOverlayActionSafe="false"
        maskPushIn="0.025"
        maskPushInEnabled="true"
        xmlns:scen="http://caliri.com/motion/scene"
        endFrame="{endFrame}"
        gridHorizontalSections="5"
        cameraOperator=""
        tvOverlayHD="true"
        aspectMaskText="false"
        aspectMaskCrosshairs="false"
        stereoExposureL="1">

  <scen:pass
        name="X1"
        automatic="true"
        color="-13092808"
        dmx="">

  <scen:edl/>

    <scen:cameraSettings camera="UScreenCapture">
      <scen:setting value="TIFF" property="Output Format"/>
      <scen:setting value="No Averaging" property="Frame Averaging"/>
      <scen:setting value="Off" property="Noise Reduction"/>
    </scen:cameraSettings>

    <scen:cameraSettings camera="Canon EOS 700D">
      <scen:setting property="External Flash" value="Off"/>
      <scen:setting property="Exposure Preview Offset" value="0"/>
      <scen:setting property="Aperture" value="5.6"/>
      <scen:setting property="Shutter Speed" value="1/15"/>
      <scen:setting property="ISO" value="160"/>
      <scen:setting property="Picture Style" value="Standard"/>
      <scen:setting property="Image Quality" value="RAW + Large Fine JPG"/>
      <scen:setting property="White Balance" value="Tungsten"/>
    </scen:cameraSettings>

  <scen:audio
  	soundFileRelative="{soundFile}"
  	soundFile=""{soundFile}">
    <scen:segment
    	clipLength="{clipLength}"
    	clipOffset="0"
    	microsecondOffset="0"/>
  </scen:audio>
"""

_DMX = '\n'.join([('      <scen:channels light="0" showBadge="false" name="LIGHT" '
                   'locationX="0" expanded="false" locationY="0"/>')
                  for i in range(99)])

XML = u"""\
<scen:scene tvOverlayHD="true" tvOverlayTitleSafe="false" aspectMaskOpacity="0.25" gridVerticalSections="5" maskPushInEnabled="true" gridHorizontalSections="5" cameraOperator="" endFrame="{endFrame}" aspectMaskText="false" maskPushIn="0.025" xmlns:scen="http://caliri.com/motion/scene" stereoExposureL="1" aspectMaskShow="true" stereoExposureR="1" aspectMask="1.85" aspectMaskCrosshairs="false" videoCompressionLevel="100" tvOverlayActionSafe="false">
  <scen:pass automatic="true" dmx="" name="X1" color="-13092808">
    <scen:cameraSettings camera="UScreenCapture">
      <scen:setting property="Output Format" value="TIFF"/>
      <scen:setting property="Frame Averaging" value="No Averaging"/>
      <scen:setting property="Noise Reduction" value="Off"/>
    </scen:cameraSettings>
    <scen:cameraSettings camera="Canon EOS 700D">
      <scen:setting property="External Flash" value="Off"/>
      <scen:setting property="Exposure Preview Offset" value="0"/>
      <scen:setting property="Aperture" value="5.6"/>
      <scen:setting property="Shutter Speed" value="1/15"/>
      <scen:setting property="ISO" value="100"/>
      <scen:setting property="Picture Style" value="Standard"/>
      <scen:setting property="Image Quality" value="RAW + Large Fine JPG"/>
      <scen:setting property="White Balance" value="Tungsten"/>
    </scen:cameraSettings>
    <scen:cameraSettings camera="Canon EOS 7D">
      <scen:setting property="External Flash" value="Off"/>
      <scen:setting property="Exposure Preview Offset" value="0"/>
      <scen:setting property="Aperture" value="00"/>
      <scen:setting property="Shutter Speed" value="1/125"/>
      <scen:setting property="ISO" value="100"/>
      <scen:setting property="Picture Style" value="Standard"/>
      <scen:setting property="Image Quality" value="Med Normal JPG"/>
      <scen:setting property="White Balance" value="Tungsten"/>
    </scen:cameraSettings>
  </scen:pass>
  <scen:xnote name="NOTES">
    <scen:note alert="false" message="start" frame="{cut_in}"/>
    <scen:note alert="false" message="end" frame="{cut_out}"/>
  </scen:xnote>  <scen:edl/>
  <scen:audio soundFileRelative="{soundFile}" soundFile="{soundFile}">
    <scen:segment microsecondOffset="249999" clipLength="{clipLength}" clipOffset="0"/>
  </scen:audio>
  <scen:stereoSetup underslung="false" p0="0" leftEyeDominant="true" p1="10" p2="0" p3="0" p2Enabled="false" p3Enabled="false" p1Enabled="true"/>
  <scen:dmx3Setup logicOut="" relayEvent="" liveViewX="0" liveViewY="0" soundLevel="0" logicIn="" liveViewWidth="0">
    <scen:programs name="Global">
%s
    </scen:programs>
    <scen:programs bash="true" name="Bash">
%s
    </scen:programs>
    <scen:programs exposure="0" parent="0" name="Program">
%s
    </scen:programs>
  </scen:dmx3Setup>
  <scen:mocoSetup simpleProtocol="" descPort="" stereoPort="" flairPort="" stereoPort2="" stereoPort3="" stereoPort4="" simplePort="" kuperPort="" dmxPort="" gomoEnabled="false"/>
  <scen:xsheetColumn subType="0" columnWidth="60" type="6"/>
  <scen:xsheetColumn subType="0" columnWidth="100" type="0"/>
  <scen:xsheetColumn subType="0" columnWidth="100" type="1"/>
  <scen:xsheetColumn subType="0" columnWidth="100" type="5"/>
</scen:scene>""" % (_DMX,_DMX,_DMX)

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

SCENE_ROOT = """\
{rootdir}/{scene}.dgn
{rootdir}/{scene}.dgn/DESKTOP_INI_SCENE""".split('\n')
# {rootdir}/{scene}.dgn/Tests

FILES = """\
{rootdir}/{scene}.dgn/{scene}_Take_{take}/take.xml
{rootdir}/{scene}.dgn/{scene}_Take_{take}/DESKTOP_INI_TAKE""".split('\n')

FRAME ='{rootdir}/{scene}.dgn/{scene}_Take_{take}/{scene}_{take}_X1/{scene}_{take}_X1_%04d.%s'

##{scene_dir}/{take}/{scene}_t{takenum}_X1/DESKTOP_INI_TAKE
##{scene_dir}/{take}/{scene}_t{takenum}_backup
##{scene_dir}/{take}/{scene}_t{takenum}_backup/take.xml
##{scene_dir}/{take}/{scene}_t{takenum}_feed
##{scene_dir}/{take}/{scene}_t{takenum}_feed/hq
##{scene_dir}/{take}/{scene}_t{takenum}_X1



THUMBNAIL = ("{'filmstrip_sizes': '320', 'thumbnail_sizes': '64,128,240,320,512,720', "
             "'version_id': 7574L, 'step': 'comp', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/5865//q002.0_s001.0_thumbnail_%i.jpg', "
             "'source_out': 59L, 'created_at': datetime.datetime(2014, 3, 9, 4, 20, 44, 349000), "
             "'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/5865//q002.0_s001.0_filmstrip_%i.jpg', 'source_in': 1L,"
             "'thumbnail_sourceframe': 31, 'source': Path(u'N:/solan/footage/q002.0/shots/q002.0_s001.0/output_comp/v001/q002.0_s001.0_comp_v001.%04d.%s'), "
             "'ext': u'jpeg', 'filmstrip_gapsize': 3L, 'filmstrip_frames': 20, 'shot_id': 7574L}")
