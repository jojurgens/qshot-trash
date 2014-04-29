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
        endFrame="99"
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
    	clipLength="4124999"
    	clipOffset="0"
    	microsecondOffset="0"/>
  </scen:audio>
""".format(
	   endFrame = 99,
       soundFile = 'N:/.SyncArchive/solan2/editorial/sequences/q005.0/audio/q005.0_s004.0_v001.wav',
       clipLength = 4124999)
