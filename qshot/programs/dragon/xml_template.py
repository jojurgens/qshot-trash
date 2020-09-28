import os
import qshot
_DMX = '\n'.join([('      <scen:channels light="0" showBadge="false" name="LIGHT" '
                   'locationX="0" locationY="0" expanded="false"/>')
                  for i in range(99)])


XML = u"""\
<scen:scene endFrame="[endFrame]" maskPushInSliderEnabled="false" aspectMaskShow="true" maskPushInEnabled="true" cameraOperator="" stereoExposureL="1" aspectMask="1.85" aspectMaskText="false" aspectMaskSafeShowing="true" xmlns:scen="http://caliri.com/motion/scene" stereoExposureR="1" aspectMaskSafeVertical="3.2" maskPushIn="0.025"  videoCompressionLevel="88">
  <scen:pass automatic="true" dmx="" color="-13092808" name="X1">
    <scen:cameraSettings camera="Canon EOS 7D">
      <scen:setting property="External Flash" value="Off"/>
      <scen:setting property="Exposure Preview Offset" value="+ 4"/>
      <scen:setting property="Aperture" value="22"/>
      <scen:setting property="Shutter Speed" value="1&quot;"/>
      <scen:setting property="ISO" value="160"/>
      <scen:setting property="Picture Style" value="Standard"/>
      <scen:setting property="Image Quality" value="RAW + Large Fine JPG"/>
      <scen:setting property="White Balance" value="Tungsten"/>
    </scen:cameraSettings>
  </scen:pass>
  <scen:xnote name="NOTES">
    <scen:note message="start" frame="[shot_in]" alert="false"/>
    <scen:note message="end" frame="[shot_out]" alert="false"/>
  </scen:xnote>

  [KARDEMOMME_COMMENT_START]
  <scen:xnote name="SOUND" alertable="false"/>
  <scen:xnote name="NORWEGIAN" alertable="false"/>
  <scen:xnote name="ENGLISH" alertable="false"/>

  <scen:xnote name="QSHOT" alertable="false"/>
    <scen:note alert="false" frame="1" message="slate_id:[[slate_id]]"/>
    <scen:note alert="false" frame="1" message="slatename:slatename]]"/>
    <scen:note alert="false" frame="2" message="shot_id:[[shot_id]]"/>
    <scen:note alert="false" frame="2" message="shotname:[[shotname]]"/>
    <scen:note alert="false" frame="3" message="take_id:[[take_id]]"/>
  </scen:xnote>
  [KARDEMOMME_COMMENT_END]

  <scen:edl/>
  [KARDEMOMME_COMMENT_START]
  <scen:audio soundFileRelative="[soundFile]" soundFile="[soundFile]">
    <scen:segment microsecondOffset="[microsecondOffset]" clipLength="[clipLength]" clipOffset="0"/>
  </scen:audio>
  [KARDEMOMME_COMMENT_END]
  <scen:stereoSetup leftEyeDominant="true" p0="0" p1="10" p2="0" p3="0" p3Enabled="false" underslung="false" p1Enabled="true" p2Enabled="false"/>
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

def take_xml(projectname, endFrame, shot_in, shot_out, soundFile, clipLength, microsecondOffset):
    """Builds the contents of a DragonFrame ``take.xml`` file.

    The following substitution strings are required:

    * endFrame (total length with handles)
    * shot_in
    * shot_out
    * soundFile
    * clipLength (audio length)

    """
    args = locals().copy()
    #canon_700d = CANON_700D
    if projectname==qshot.KARDEMOMMEBY:
        # Leave out the extra dialogue columns
        args['KARDEMOMME_COMMENT_START'] = '<!--'
        args['KARDEMOMME_COMMENT_END'] = '-->'
    if endFrame==-1:
        args['endFrame'] = 10
    return XML.format(**args)




# maskPushIn="0.0125" > 0.0125

##    <scen:note alert="false" message="start" frame="{shot_in}"/>
##    <scen:note alert="false" message="end" frame="{shot_out}"/>

#OLD <scen:scene endFrame="[endFrame]" maskPushInSliderEnabled="false" aspectMaskShow="true" maskPushInEnabled="true" cameraOperator="" stereoExposureL="1" aspectMask="1.85" aspectMaskText="false" aspectMaskSafeShowing="true" xmlns:scen="http://caliri.com/motion/scene" stereoExposureR="1" aspectMaskSafeVertical="3.2" maskPushIn="0.025"  videoCompressionLevel="88">
#NEW <scen:scene maskPushInEnabled="true" videoCompressionLevel="88" aspectMaskSafeShowing="true" aspectMask="1.85" maskPushInSliderEnabled="false" xsheetPaperWidth="11" xmlns:scen="http://caliri.com/motion/scene" aspectMaskShow="true" aspectMaskSafeVertical="3.2" stereoExposureL="1" aspectMaskText="false" maskPushIn="0.025" stereoExposureR="1">

# new in first line: xsheetPaperWidth="11" - havent bothered
"""
NEW
  <scen:stereoSetup p0="0" p1="10" p2="0" p3="0" leftEyeDominant="true" underslung="false" p2Enabled="false" p3Enabled="false" p1Enabled="true"/>
  <scen:dmx3Setup soundLevel="0" liveViewWidth="0" liveViewX="0" liveViewY="0">
"""

# removed from dmx line: logicOut="" relayEvent=""

##CANON_700D = """
##
##    <scen:cameraSettings camera="Canon EOS 700D">
##      <scen:setting property="External Flash" value="Off"/>
##      <scen:setting property="Exposure Preview Offset" value="0"/>
##      <scen:setting property="Aperture" value="5.6"/>
##      <scen:setting property="Shutter Speed" value="1/15"/>
##      <scen:setting property="ISO" value="100"/>
##      <scen:setting property="Picture Style" value="Standard"/>
##      <scen:setting property="Image Quality" value="RAW + Large Fine JPG"/>
##      <scen:setting property="White Balance" value="Tungsten"/>
##    </scen:cameraSettings>
##"""
##CANON_700D = ''
