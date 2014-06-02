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
      <scen:setting value="Off" property="External Flash"/>
      <scen:setting value="0" property="Exposure Preview Offset"/>
      <scen:setting value="5.6" property="Aperture"/>
      <scen:setting value="1/15" property="Shutter Speed"/>
      <scen:setting value="100" property="ISO"/>
      <scen:setting value="Standard" property="Picture Style"/>
      <scen:setting value="RAW + Large Fine JPG" property="Image Quality"/>
      <scen:setting value="Tungsten" property="White Balance"/>
    </scen:cameraSettings>

  <scen:audio
  	soundFileRelative="N:/.SyncArchive/solan2/editorial/sequences/q005.0/audio/q005.0_s004.0_v001.wav"
  	soundFile="N:/.SyncArchive/solan2/editorial/sequences/q005.0/audio/q005.0_s004.0_v001.wav">
    <scen:segment
    	clipLength="{clipLength}"
    	clipOffset="0"
    	microsecondOffset="0"/>
  </scen:audio>
"""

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
