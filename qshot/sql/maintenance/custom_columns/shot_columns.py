"""
_color (Unicode)
  SELECT projectname, id, code, _color FROM Shot WHeRE _color IS NOT NULL AND _color!=''
	solan2_animatic4...........138
	solan2.....................891
	solan2_animatic35.........1082
	solan2_animatic2..........1096

comp_week (Integer)
  SELECT projectname, id, code, comp_week FROM Shot WHeRE comp_week IS NOT NULL
	solan2.....................567

lut (Unicode)
  SELECT projectname, id, code, lut FROM Shot WHeRE lut IS NOT NULL AND lut!=''
	solan2.....................317

old_name (Unicode)
  SELECT projectname, id, code, old_name FROM Shot WHeRE old_name IS NOT NULL AND old_name!=''
	solan2_animatic4...........155
	solan2.....................965

path_root (Unicode)
  SELECT projectname, id, code, path_root FROM Shot WHeRE path_root IS NOT NULL AND path_root!=''
	fjordland_alver..............3
	hunderfossen_rollercoaster....7
	kongsberg...................17
	hakkebakke_pilot............21
	big_buck_bunny..............31
	knerten_02.................317
	knerten_03................1065

published (Date)
  SELECT projectname, id, code, published FROM Shot WHeRE published IS NOT NULL
	rulletrappen...............112

##sched_anim (Unicode)
##  SELECT projectname, id, code, sched_anim FROM Shot WHeRE sched_anim IS NOT NULL AND sched_anim!=''
##	solan2_animatic4.............1
##	solan3_purgatory.............2
##	hakkebakke_purgatory.........3
##	hakkebakke.................915
##	solan2.....................936
##	solan3....................1057

sched_date (Date)
  SELECT projectname, id, code, sched_date FROM Shot WHeRE sched_date IS NOT NULL
	solan3_purgatory.............2
	solan2_animatic4............11
	solan3......................11
	hakkebakke_purgatory........15
	solan2.....................804
	hakkebakke.................889

sched_unit (Integer)
  SELECT projectname, id, code, sched_unit FROM Shot WHeRE sched_unit IS NOT NULL
	solan3_purgatory.............1
	solan2_animatic4............11
	solan3......................12
	hakkebakke_purgatory........15
	solan2.....................807
	hakkebakke.................889

shoot_finished (Date)
  SELECT projectname, id, code, shoot_finished FROM Shot WHeRE shoot_finished IS NOT NULL
	.............................1
	solan3.....................727
	hakkebakke.................954
	solan2.....................955

shoot_started (Date)
  SELECT projectname, id, code, shoot_started FROM Shot WHeRE shoot_started IS NOT NULL
	.............................2
	solan3.....................759
	solan2.....................956
	hakkebakke.................966

shortname (Unicode)
  SELECT projectname, id, code, shortname FROM Shot WHeRE shortname IS NOT NULL AND shortname!=''
	test_project.................9
	solan3.......................9
	solan2_animatic4...........155
	solan2.....................968
	solan2_animatic35.........1082
	solan2_animatic2..........1096

sm_anim (Unicode)
  SELECT projectname, id, code, sm_anim FROM Shot WHeRE sm_anim IS NOT NULL AND sm_anim!=''
	qshot_test_project...........1
	elias........................1
	solan1_textless2.............1
	kutoppen2....................2
	solan2_animatic3.............3
	solan3_purgatory.............4
	test_project.................9
	............................13
	kardemommeby................13
	hakkebakke_purgatory........14
	odd.........................15
	momme.......................16
	solan2_animatic4............27
	hakkebakke.................108
	sabeltann..................158
	solan3.....................160
	solan2_animatic35..........162
	solan2.....................169
	solan2_animatic2...........173
	solan......................245

sm_anm_cuts (Unicode)
  SELECT projectname, id, code, sm_anm_cuts FROM Shot WHeRE sm_anm_cuts IS NOT NULL AND sm_anm_cuts!=''
	solan2_animatic3...........444
	solan2_animatic2...........444

sm_anm_source (Unicode)
  SELECT projectname, id, code, sm_anm_source FROM Shot WHeRE sm_anm_source IS NOT NULL AND sm_anm_source!=''
	solan3.......................7
	test_project.................9
	solan2_animatic4...........362
	solan2_animatic3...........576
	solan2....................1012
	solan2_animatic2..........1059
	solan2_animatic35.........1083

sm_breakdown_status (Unicode)
  SELECT projectname, id, code, sm_breakdown_status FROM Shot WHeRE sm_breakdown_status IS NOT NULL AND sm_breakdown_status!=''
	solan3.......................7
	solan2_animatic3............10
	knutsen.....................68
	solan2_animatic4...........176
	solan2.....................968
	solan2_animatic35.........1086

sm_camera (Unicode)
  SELECT projectname, id, code, sm_camera FROM Shot WHeRE sm_camera IS NOT NULL AND sm_camera!=''
	sabeltann....................1
	solan2_animatic3.............2
	solan3_purgatory.............2
	test_project.................4
	solan1_textless2.............5
	None.........................6
	hakkebakke_purgatory........10
	hakkebakke..................55
	solan2_animatic4............59
	kardemommeby................81
	momme.......................87
	knerten4....................98
	solan2.....................183
	solan3.....................225
	solan2_animatic35..........228
	solan2_animatic2...........231
	solan......................239

sm_cheese (Unicode)
  SELECT projectname, id, code, sm_cheese FROM Shot WHeRE sm_cheese IS NOT NULL AND sm_cheese!=''
	solan2_animatic3.............4
	solan2_animatic4............36
	solan2_animatic35..........101
	solan2_animatic2...........108
	solan2.....................110

sm_custom_light (Unicode)
  SELECT projectname, id, code, sm_custom_light FROM Shot WHeRE sm_custom_light IS NOT NULL AND sm_custom_light!=''
	solan3.......................5

sm_mattepaint (Unicode)
  SELECT projectname, id, code, sm_mattepaint FROM Shot WHeRE sm_mattepaint IS NOT NULL AND sm_mattepaint!=''
	sabeltann....................1
	rekorden.....................1
	kardemommeby.................2
	solan2_animatic3.............3
	elias........................3
	hakkebakke_purgatory.........5
	solan2_animatic4............11
	hakkebakke..................48
	solan3_purgatory............68
	solan2_animatic2...........119
	solan2_animatic35..........124
	solan2.....................208
	solan3.....................244
	knerten4...................956

sm_moco (Unicode)
  SELECT projectname, id, code, sm_moco FROM Shot WHeRE sm_moco IS NOT NULL AND sm_moco!=''
	elias........................1
	solan2_animatic3.............3
	solan3_purgatory.............5
	hakkebakke_purgatory........10
	solan2_animatic4............12
	kutoppen2...................24
	hakkebakke..................31
	solan2......................70
	solan2_animatic35...........82
	solan2_animatic2...........102
	solan3.....................109
	None.......................135
	kardemommeby...............800
	knerten4..................1014
	momme.....................1219

sm_notes (Unicode)
  SELECT projectname, id, code, sm_notes FROM Shot WHeRE sm_notes IS NOT NULL AND sm_notes!=''
	aukrust_cg_assets............1
	knutsen2.....................2
	heltsuper....................2
	test_project2................5
	odd..........................7
	test_project.................8
	solan2_animatic3............16
	kardemommeby................22
	kongsberg_uae...............34
	hakkebakke_purgatory........85
	............................88
	momme......................188
	kutoppen2..................196
	solan2_animatic4...........206
	solan3_purgatory...........221
	sabeltann..................281
	hakkebakke.................546
	solan3.....................697
	solan2.....................816
	solan2_animatic35..........897
	knerten5...................900
	knerten4...................956
	solan2_animatic2...........985

sm_passes (Unicode)
  SELECT projectname, id, code, sm_passes FROM Shot WHeRE sm_passes IS NOT NULL AND sm_passes!=''
	solan2_animatic3.............3
	test_project.................4
	hakkebakke_purgatory.........9
	solan2_animatic4............16
	None........................23
	solan3_purgatory............25
	kardemommeby................29
	momme.......................31
	solan2_animatic35...........62
	solan2_animatic2............72
	solan2......................79
	hakkebakke..................84
	solan3.....................111
	knerten4...................381

sm_prop_anim (Unicode)
  SELECT projectname, id, code, sm_prop_anim FROM Shot WHeRE sm_prop_anim IS NOT NULL AND sm_prop_anim!=''
	solan1_textless2.............1
	hakkebakke_purgatory.........5
	solan2_animatic3............13
	solan.......................67
	solan2_animatic4...........183
	solan2_animatic2...........588
	solan2_animatic35..........635
	solan2.....................720

sm_prop_special (Unicode)
  SELECT projectname, id, code, sm_prop_special FROM Shot WHeRE sm_prop_special IS NOT NULL AND sm_prop_special!=''
	solan1_textless2............10
	solan......................187

sm_puppet (Unicode)
  SELECT projectname, id, code, sm_puppet FROM Shot WHeRE sm_puppet IS NOT NULL AND sm_puppet!=''
	hakkebakke_purgatory.........3
	hakkebakke...................4
	test_project.................6
	solan1_textless2.............6
	solan2_animatic3............15
	solan2_animatic4...........246
	solan......................522
	solan2.....................962
	solan2_animatic35.........1012
	solan2_animatic2..........1028

sm_puppet_count (Integer)
  SELECT projectname, id, code, sm_puppet_count FROM Shot WHeRE sm_puppet_count IS NOT NULL
	knerten5.....................1
	2020_partnertrailer..........1
	z-test.......................2
	true_arctic_salmon...........4
	reven........................6
	kardemomme_pitch.............8
	2020_for_our_air.............8
	kardemommeby.................9
	kutoppen....................19
	hakkebakke_pilot............21
	solan1_textless2............30
	kongsberg_norconsult........30
	kutoppen2...................30
	cellgene....................47
	...........................116
	hakkebakke_purgatory.......119
	solan2_animatic2x..........160
	solan2_animatic............167
	knutsen2...................202
	solan_temp.................356
	solan2_animatic4...........375
	solan3_purgatory...........405
	solan2_animatic3...........595
	sabeltann..................610
	hakkebakke................1011
	solan2_animatic35.........1090
	solan2_animatic2..........1096
	solan2....................1154
	solan3....................1343
	solan.....................1479

sm_rig (Unicode)
  SELECT projectname, id, code, sm_rig FROM Shot WHeRE sm_rig IS NOT NULL AND sm_rig!=''
	.............................1
	sabeltann....................1
	solan2_animatic3.............5
	test_project.................9
	solan3......................13
	odd.........................26
	hakkebakke_purgatory........27
	solan2_animatic4............88
	solan......................158
	hakkebakke.................263
	solan2.....................276
	solan2_animatic35..........306
	solan2_animatic2...........322
	knerten4..................1016

sm_set (Unicode)
  SELECT projectname, id, code, sm_set FROM Shot WHeRE sm_set IS NOT NULL AND sm_set!=''
	.............................1
	solan3_purgatory.............4
	test_project.................6
	solan2_animatic3............10
	hakkebakke_purgatory........39
	solan2_animatic4............53
	solan3......................69
	odd........................134
	solan2_animatic35..........249
	solan2_animatic2...........295
	solan2.....................323
	hakkebakke.................390

##sm_shoot_comment (Unicode)
##  SELECT projectname, id, code, sm_shoot_comment FROM Shot WHeRE sm_shoot_comment IS NOT NULL AND sm_shoot_comment!=''

sm_vfx (Unicode)
  SELECT projectname, id, code, sm_vfx FROM Shot WHeRE sm_vfx IS NOT NULL AND sm_vfx!=''
	sabeltann....................1
	kardemommeby.................1
	test_project.................4
	solan2_animatic3.............6
	solan1_textless2............19
	hakkebakke_purgatory........23
	odd.........................25
	solan2_animatic4............44
	solan3_purgatory............73
	solan2_animatic35..........159
	solan2_animatic2...........169
	hakkebakke.................210
	solan2.....................247
	solan3.....................290
	solan......................403

splitscreen (Unicode)
  SELECT projectname, id, code, splitscreen FROM Shot WHeRE splitscreen IS NOT NULL AND splitscreen!=''
	solan2......................54

vfx_5k (Boolean)
  SELECT projectname, id, code, vfx_5k FROM Shot WHeRE vfx_5k IS NOT NULL AND vfx_5k!=0
	solan2.......................1
	solan3.......................3
	hakkebakke..................39

vfx_backdrop (Boolean)
  SELECT projectname, id, code, vfx_backdrop FROM Shot WHeRE vfx_backdrop IS NOT NULL AND vfx_backdrop!=0
	sabeltann....................1
	solan3.......................4
	hakkebakke_purgatory........45
	hakkebakke.................376

vfx_cg (Boolean)
  SELECT projectname, id, code, vfx_cg FROM Shot WHeRE vfx_cg IS NOT NULL AND vfx_cg!=0
	.............................1
	solan2_animatic3.............1
	sabeltann....................1
	solan2_animatic4.............5
	hakkebakke_purgatory.........6
	solan.......................27
	solan2_animatic2............34
	solan2......................64
	solan2_animatic35...........72
	hakkebakke..................80
	solan3_purgatory...........162
	solan3.....................596

vfx_chromakey (Boolean)
  SELECT projectname, id, code, vfx_chromakey FROM Shot WHeRE vfx_chromakey IS NOT NULL AND vfx_chromakey!=0
	sabeltann....................1
	rekorden.....................1
	.............................3
	solan1_textless2.............8
	solan2_animatic3............11
	hakkebakke_purgatory........21
	solan2_animatic4............65
	solan3_purgatory...........111
	hakkebakke.................290
	solan2_animatic2...........323
	solan2.....................346
	solan2_animatic35..........373
	solan......................499
	solan3.....................622

vfx_comp (Boolean)
  SELECT projectname, id, code, vfx_comp FROM Shot WHeRE vfx_comp IS NOT NULL AND vfx_comp!=0
	.............................3
	solan2_animatic3............15
	hakkebakke_purgatory........31
	solan2_animatic4...........115
	solan3_purgatory...........214
	hakkebakke.................395
	solan2_animatic2...........525
	solan2_animatic35..........547
	solan2.....................721
	solan3....................1012

vfx_deflicker (Boolean)
  SELECT projectname, id, code, vfx_deflicker FROM Shot WHeRE vfx_deflicker IS NOT NULL AND vfx_deflicker!=0
	sabeltann....................1
	solan3......................63
	solan2......................95
	hakkebakke.................354

vfx_mattepainting (Boolean)
  SELECT projectname, id, code, vfx_mattepainting FROM Shot WHeRE vfx_mattepainting IS NOT NULL AND vfx_mattepainting!=0
	elias........................1
	kardemommeby.................1
	solan3_purgatory.............1
	.............................2
	solan2_animatic3.............6
	solan1_textless2.............8
	solan3......................16
	hakkebakke_purgatory........17
	solan2_animatic4............40
	solan2_animatic35..........153
	solan2_animatic2...........153
	hakkebakke.................155
	solan2.....................207
	solan......................497
	knerten4..................1014

vfx_prep (Boolean)
  SELECT projectname, id, code, vfx_prep FROM Shot WHeRE vfx_prep IS NOT NULL AND vfx_prep!=0
	hakkebakke...................2
	solan3.......................3
	solan2_animatic3.............9
	solan2_animatic4............70
	solan2_animatic2...........329
	solan2_animatic35..........377
	solan2.....................391

vfx_rigremoval (Boolean)
  SELECT projectname, id, code, vfx_rigremoval FROM Shot WHeRE vfx_rigremoval IS NOT NULL AND vfx_rigremoval!=0
	sabeltann....................1
	solan3_purgatory.............1
	solan3......................11
	solan2_animatic3............13
	hakkebakke_purgatory........25
	solan2_animatic4............67
	solan......................112
	solan2_animatic2...........241
	solan2_animatic35..........265
	solan2.....................267
	hakkebakke.................282

vfx_roto (Boolean)
  SELECT projectname, id, code, vfx_roto FROM Shot WHeRE vfx_roto IS NOT NULL AND vfx_roto!=0
	None.........................1
	solan2_animatic3.............2
	solan3.......................2
	hakkebakke...................6
	solan2_animatic4............20
	kardemommeby................34
	solan2_animatic2............47
	solan2......................77
	solan2_animatic35...........92

vfx_setextension (Boolean)
  SELECT projectname, id, code, vfx_setextension FROM Shot WHeRE vfx_setextension IS NOT NULL AND vfx_setextension!=0
	.............................1
	solan2_animatic3.............2
	solan........................5
	solan3_purgatory.............5
	solan2_animatic4.............9
	hakkebakke_purgatory........14
	solan3......................31
	solan2......................44
	hakkebakke..................52
	solan2_animatic35...........71
	solan2_animatic2............72
	kardemommeby...............185

vfx_tracking (Boolean)
  SELECT projectname, id, code, vfx_tracking FROM Shot WHeRE vfx_tracking IS NOT NULL AND vfx_tracking!=0
	solan2_animatic3.............1
	solan2_animatic4.............1
	sabeltann....................1
	hakkebakke_purgatory.........1
	solan3_purgatory.............2
	solan2......................15
	solan2_animatic35...........16
	solan2_animatic2............17
	solan3......................19
	hakkebakke..................22

xsheet_audio_offset (Integer)
  SELECT projectname, id, code, xsheet_audio_offset FROM Shot WHeRE xsheet_audio_offset IS NOT NULL
	solan2.....................971

xsheet_created (Date)
  SELECT projectname, id, code, xsheet_created FROM Shot WHeRE xsheet_created IS NOT NULL
	kardemommeby.................1
	.............................3
	hakkebakke_purgatory........49
	solan3_purgatory...........185
	hakkebakke.................942
	solan2.....................978
	solan3....................1275
"""
COLUMNS = {
    # momme: 13
    'sm_anim': {'column_info': {'name': 'Animation Comments'},
                'default': u'',
                'length': 1000,
                'name': 'sm_anim',
                'type': 'Unicode'},
    # momme: 81
    'sm_camera': {'column_info': {'name': 'Camera Comments'},
                  'default': u'',
                  'length': 260,
                  'name': 'sm_camera',
                  'type': 'Unicode'},
    'sm_custom_light': {'column_info': {'name': 'Custom Light'},
                        'default': u'',
                        'length': 128,
                        'name': 'sm_custom_light',
                        'type': 'Unicode'},
    # momme: 2
    'sm_mattepaint': {'column_info': {'name': 'Mattepaint'},
                      'default': u'',
                      'length': 256,
                      'name': 'sm_mattepaint',
                      'type': 'Unicode'},
    # momme: 800
    'sm_moco': {'column_info': {'name': 'Moco'},
                'default': u'',
                'length': 200,
                'name': 'sm_moco',
                'type': 'Unicode'},

    # momme: 22
    'sm_notes': {'column_info': {'name': 'Breakdown Comments'},
                 'default': u'',
                 'length': 800,
                 'name': 'sm_notes',
                 'type': 'Unicode'},

    # momme: 29
    'sm_passes': {'column_info': {'name': 'Layers to shoot'},
                  'default': u'',
                  'length': 400,
                  'name': 'sm_passes',
                  'type': 'Unicode'},

    'sm_prop_anim': {'column_info': {'name': 'Prop Comments'},
                     'default': u'',
                     'length': 256,
                     'name': 'sm_prop_anim',
                     'type': 'Unicode'},
    'sm_prop_special': {'column_info': {'name': 'Special Props'},
                     'default': u'',
                     'length': 256,
                     'name': 'sm_prop_special',
                     'type': 'Unicode'},
    'sm_rig': {'column_info': {'name': 'Rig Comments'},
               'default': u'',
               'length': 1111,
               'name': 'sm_rig',
               'type': 'Unicode'},
    'sm_set': {'column_info': {'name': 'Set Comments'},
               'default': u'',
               'length': 512,
               'name': 'sm_set',
               'type': 'Unicode'},
    'sm_shoot_comment': {'column_info': {'name': 'Shoot Comments'},
                         'default': u'',
                         'length': 32,
                         'name': 'sm_shoot_comment',
                         'type': 'Unicode'},

    # momme: 1
    'sm_vfx': {'column_info': {'name': 'Vfx Comments'},
               'default': u'',
               'length': 1000,
               'name': 'sm_vfx',
               'type': 'Unicode'},


    'vfx_5k': {'default': False, 'name': 'vfx_5k', 'type': 'Boolean'},
    'vfx_backdrop': {'default': False,
                     'name': 'vfx_backdrop',
                     'type': 'Boolean'},
    'vfx_cg': {'default': False, 'name': 'vfx_cg', 'type': 'Boolean'},
    'vfx_chromakey': {'default': False,
                      'name': 'vfx_chromakey',
                      'type': 'Boolean'},
    'vfx_comp': {'default': False,
                 'name': 'vfx_comp',
                 'type': 'Boolean'},
    'vfx_deflicker': {'default': False,
                      'name': 'vfx_deflicker',
                      'type': 'Boolean'},

    # momme 1
    'vfx_mattepainting': {'default': False,
                          'name': 'vfx_mattepainting',
                          'type': 'Boolean'},
    'vfx_prep': {'default': False,
                 'name': 'vfx_prep',
                 'type': 'Boolean'},
    'vfx_rigremoval': {'default': False,
                       'name': 'vfx_rigremoval',
                       'type': 'Boolean'},

    # momme: 34
    'vfx_roto': {'default': False,
                 'name': 'vfx_roto',
                 'type': 'Boolean'},

    # momme: 185
    'vfx_setextension': {'default': False,
                         'name': 'vfx_setextension',
                         'type': 'Boolean'},
    'vfx_tracking': {'default': False,
                     'name': 'vfx_tracking',
                     'type': 'Boolean'},

    'xsheet_audio_offset': {'name': 'xsheet_audio_offset',
                            'type': 'Integer'},
    'xsheet_created': {'name': 'xsheet_created', 'type': 'Date'},
##    }
##
##SCHEMA = {
####
####    #'comments':   {'name': 'comments', 'type': 'Unicode'}, NOTE!
####    #'screenplay': {'name': 'screenplay', 'type': 'Unicode'},NOTE!
##   #'shoot_week': {'name': 'shoot_week', 'type': 'Integer'}, used for Reel on Elias
##
##    }
##
##SCHEMA.update({
    'path_root':  {'name': 'path_root', 'type': 'Unicode'},
    'published':  {'name': 'published', 'type': 'Date'},
    'shortname': {'name': 'shortname', 'type': 'Unicode'},
##    '_color': {'name': '_color', 'type': 'Unicode', 'column_info': {'name': 'Shot Display Color'}},
    'old_name': {'name': 'old_name', 'type': 'Unicode'},
    'comp_week': {'name': 'comp_week', 'type': 'Integer'},
    'lut': {'name': 'lut', 'type': 'Unicode'},
    'splitscreen': {'name': 'splitscreen', 'type': 'Unicode'},
    'sm_cheese': {'name': 'sm_cheese', 'type': 'Unicode'},
    'sm_puppet': {'name': 'sm_puppet', 'type': 'Unicode', 'column_info': {'name': 'Puppets'}},
##    'sched_anim':  {'name': 'sched_anim', 'type': 'Unicode', 'column_info': {'name': 'Schedule Anim'}},
    'sched_date':  {'name': 'sched_date', 'type': 'Date', 'column_info': {'name': 'Schedule Date'}},
    'sched_unit':  {'name': 'sched_unit', 'type': 'Integer', 'column_info': {'name': 'Schedule Unit'}},
    'shoot_started':  {'name': 'shoot_started', 'type': 'Date'},
    'shoot_finished':  {'name': 'shoot_finished', 'type': 'Date'},
    'sm_anm_cuts':  {'name': 'sm_anm_cuts', 'type': 'Unicode', 'column_info': {'name': 'Anim Cuts'}},
    'sm_anm_source':  {'name': 'sm_anm_source', 'type': 'Unicode', 'column_info': {'name': 'Anim Source'}},
    'sm_breakdown_status':  {'name': 'sm_breakdown_status', 'type': 'Unicode'},

    # momme: 9
    'sm_puppet_count':  {'name': 'sm_puppet_count', 'type': 'Integer'}
    }