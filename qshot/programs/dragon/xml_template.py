import os
_DMX = '\n'.join([('      <scen:channels light="0" showBadge="false" name="LIGHT" '
                   'locationX="0" expanded="false" locationY="0"/>')
                  for i in range(99)])

CANON_700D = """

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
"""
CANON_700D = ''


# maskPushIn="0.0125" > 0.0125

XML = u"""\
<scen:scene aspectMaskText="false" aspectMaskSafeVertical="3.200000000000003" aspectMaskOpacity="0.25" maskPushInEnabled="true" endFrame="{endFrame}" aspectMaskShow="true" tvOverlayHD="true" stereoExposureL="1" gridHorizontalSections="5" aspectMaskSafeShowing="true" maskPushIn="0.025" gridVerticalSections="5" stereoExposureR="1" tvOverlayTitleSafe="false" videoCompressionLevel="100" maskPushInSliderEnabled="false" xmlns:scen="http://caliri.com/motion/scene" tvOverlayActionSafe="false" cameraOperator="" aspectMask="1.85">
  <scen:pass automatic="true" dmx="" name="X1" color="-13092808">
    <scen:cameraSettings camera="UScreenCapture">
      <scen:setting property="Output Format" value="TIFF"/>
      <scen:setting property="Frame Averaging" value="No Averaging"/>
      <scen:setting property="Noise Reduction" value="Off"/>
    </scen:cameraSettings>{canon_700d}
    <scen:cameraSettings exposureValue="-18" camera="Canon EOS 7D">
      <scen:setting property="External Flash" value="Off"/>
      <scen:setting property="Exposure Preview Offset" value="0"/>
      <scen:setting property="Aperture" value="00"/>
      <scen:setting property="Shutter Speed" value="1/125"/>
      <scen:setting property="ISO" value="100"/>
      <scen:setting property="Picture Style" value="Standard"/>
      <scen:setting property="Image Quality" value="RAW + Large Fine JPG"/>
      <scen:setting property="White Balance" value="Tungsten"/>
    </scen:cameraSettings>
  </scen:pass>
  <scen:xnote name="NOTES">
    <scen:note alert="false" message="start" frame="{shot_in}"/>
    <scen:note alert="false" message="end" frame="{shot_out}"/>
  </scen:xnote>
  <scen:xnote alertable="false" name="SOUND"/>
  <scen:xnote alertable="false" name="NORWEGIAN"/>
  <scen:xnote alertable="false" name="ENGLISH"/>
  <scen:edl/>
  <scen:audio soundFileRelative="{soundFile}" soundFile="{soundFile}">
    <scen:segment microsecondOffset="{microsecondOffset}" clipLength="{clipLength}" clipOffset="0"/>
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
  <scen:xsheetColumn columnWidth="60" type="6" subType="0"/>
  <scen:xsheetColumn columnWidth="49" type="0" subType="0"/>
  <scen:xsheetColumn columnWidth="74" type="1" subType="0"/>
  <scen:xsheetColumn columnWidth="46" type="5" subType="1"/>
  <scen:xsheetColumn columnWidth="72" type="5" subType="2"/>
  <scen:xsheetColumn columnWidth="59" type="5" subType="3"/>
  <scen:xsheetColumn columnWidth="190" type="5" subType="0"/>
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

def take_xml(endFrame, shot_in, shot_out, soundFile, clipLength, microsecondOffset):
    """Builds the contents of a DragonFrame ``take.xml`` file.

    The following substutition strings are required:

    * endFrame
    * shot_in
    * shot_out
    * soundFile
    * clipLength

    """
    canon_700d = CANON_700D
    return XML.format(**locals())