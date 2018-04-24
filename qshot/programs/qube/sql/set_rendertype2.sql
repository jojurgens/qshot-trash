#UPDATE `renderjob` SET `chunks` = SUM(complete, waiting, fucked, running) WHERE chunks = 0;
#SET 200000 = 200000

UPDATE `renderjob` SET `chunks` = `waiting` +`running` +`fucked` +`complete`  WHERE chunks = 0 AND id > 200000 ;

# eh?
#UPDATE renderjob AS job1
# INNER JOIN (
#  SELECT SUM(`waiting`,`running`,`fucked`,`complete`) AS `chunksum` FROM renderjob
# ) AS job2 ON job1.id = job2.id
# SET job1.chunks=job2.chunksum WHERE job1.chunks = 0


# ---------------------------------------------------------------------------
# command

UPDATE renderjob SET rendertype='command'
WHERE  id > 200000
      AND project_done = 0
      AND rendertype NOT IN ('','qshot','test')
      AND (`name` LIKE '% move%'
        OR `name` LIKE '%(qshot, %'
        OR `name` LIKE 'cmdline%'
        OR `name` LIKE ' mkdir%'
        OR `name` LIKE 'Python%'
        OR `name` LIKE 'Command%'
        OR `name` LIKE 'cache test %'
        OR `name` LIKE 'cmdrange %'
        OR `name` LIKE 'Decrypt Stage %'
        OR `name` LIKE 'pyCmdline %'
        OR `name` LIKE 'cmdrange %'
        OR `name` LIKE 'healthCheck_%'
        OR `name` LIKE 'LS TEST %'
        OR `name` LIKE 'sphere.ma%'
        OR `name` LIKE 'echoTEST %'
        OR `name` LIKE 'qtex %'
        OR `name` LIKE 'Reboot %'
        OR `name` LIKE 'echoTEST %'
        OR `name` LIKE 'jojo_test'
        OR `name` LIKE 'JOPS TEST%'
        OR `name` LIKE 'echoTEST %');

# ---------------------------------------------------------------------------
# STILL
UPDATE renderjob
SET    rendertype = 'render_still'
WHERE  id > 200000
       AND project_done = 0
       AND project_id != 999
       AND rendertype = ''
       AND ( `name` LIKE '%frame middle%'
              OR `name` LIKE '%frame first%'
              OR `name` LIKE '%frame last%'
              OR `name` LIKE '% still %'
              OR `name` LIKE '% still %arnold%'
              OR `name` LIKE '%highres still%arnold%' );

UPDATE renderjob
SET    rendertype = 'render_still'
WHERE  id > 200000
       AND project_id = 999
       AND deleted = 0
       AND chunks = 1
       AND rendertype = ''
       AND `name` LIKE '%arnold%'
       AND `name` NOT LIKE '%test%';

# ---------------------------------------------------------------------------
# PREVIEW
UPDATE renderjob
SET    rendertype = 'render_preview'
WHERE  id > 200000 
       AND project_done = 0
       AND rendertype = ''
       AND `name` LIKE '%preview%arnold%'
       AND `name` NOT LIKE '%test%' ;

# ---------------------------------------------------------------------------
# MAIN
#SELECT name, rendertype FROM renderjob

UPDATE renderjob
SET    rendertype = 'render_main'
WHERE  id > 200000
       AND project_done = 0
       AND project_id != 999
       AND rendertype = ''
       AND ( ( `name` LIKE '% main %'
               AND `name` NOT LIKE '%test%'
               AND `name` NOT LIKE '%preview%'
               AND `name` NOT LIKE '%main main%' )
              OR `name` LIKE '%_light_%');

UPDATE renderjob SET rendertype='render_main'
WHERE project_id=999 AND id > 200000
	AND deleted=0
	AND chunks>1
	AND rendertype=''
        AND `name` LIKE 'kutoppen:%main%arnold%'
	AND `name` NOT LIKE '%test%'
	AND `name` NOT LIKE '%preview%';

# ---------------------------------------------------------------------------
# TEST
UPDATE renderjob
SET    rendertype = 'render_test'
WHERE  id > 200000
       AND project_done = 0
       AND  rendertype = ''
       AND ( `name` LIKE '%test%'
              OR `name` LIKE '%benchmark%'
              OR `name` LIKE '%bechmark%'
              OR `name` LIKE '%horehelvete%' )
       AND ( `name` LIKE '%arnold%'
              OR `name` LIKE '%redshift%'
              OR `name` LIKE '%houdini%'
              OR `name` LIKE '%mantra%'
              OR `name` LIKE '%blender_farm_%' );


UPDATE renderjob
SET    rendertype = 'render_extra'
WHERE  id > 200000
       AND project_done = 0
       AND project_id != 999
       AND rendertype = ''
       AND (`name` LIKE '% bg %arnold%'
	    OR `name` LIKE '% fg %arnold%'
	    OR `name` LIKE '%custom%arnold%'
	    OR `name` LIKE '%fix%arnold%'
	    OR `name` LIKE '%cloud%arnold%'
	    OR `name` LIKE '%fx_%arnold%'
	    OR `name` LIKE '%whitewater%arnold%'
	    OR `name` LIKE '% fog%arnold%'
	    OR `name` LIKE '% bg_fog%arnold%'
	    OR `name` LIKE '% ID_light%arnold%'
	    OR `name` LIKE '% refraction_light%arnold%'
	    OR `name` LIKE '% RGBLights%arnold%'
	    OR `name` LIKE '% xRay%arnold%'
	    OR `name` LIKE '%infographics%arnold%'
	    OR `name` LIKE '%info_graphics%arnold%'
	    OR `name` LIKE '%volume%arnold%'
	    OR `name` LIKE '%shadow %arnold%'
	    OR `name` LIKE '%shadow_%arnold%'
	    OR `name` LIKE '%shadow_%arnold%'
	    OR `name` LIKE '% bg_%arnold%'
	    OR `name` LIKE '%spray %arnold%'
	    OR `name` LIKE '%redshift,%'
	    );

UPDATE renderjob
SET    rendertype = 'render_extra'
WHERE  id > 200000
       AND project_id = 999
       AND deleted = 0
       AND chunks > 1
       AND rendertype = ''
       AND `name` LIKE '%arnold%'
       AND `name` NOT LIKE '%main%'
       AND `name` NOT LIKE '%preview%'
       AND `name` NOT LIKE '%test%';
# ---------------------------------------------------------------------------
# OTHERS

UPDATE renderjob 
SET    rendertype = 'render' 
WHERE  id > 200000 
       AND project_done = 0 
       AND rendertype = '' 
       AND ( `name` LIKE '%(arnold%' 
              OR `name` LIKE '%(houdini%' 
              OR `name` LIKE '%(redshift%' 
              OR `name` LIKE '%(mantra%' ); 



UPDATE renderjob SET rendertype='qshot'    WHERE `name`  LIKE '%(qshot%'      AND rendertype!='qshot'   AND project_done=0 AND id > 200000 ;
UPDATE renderjob SET rendertype='denoise'  WHERE `name`  LIKE '%denoise%'     AND rendertype!='denoise' AND project_done=0 AND id > 200000 ;
UPDATE renderjob SET rendertype='ass'      WHERE `name`  LIKE '%(ass%'        AND rendertype!='ass'     AND project_done=0 AND id > 200000 ;
UPDATE renderjob SET rendertype='test'     WHERE `name`  LIKE '%cache test %' AND rendertype!='test'    AND project_done=0 AND id > 200000 ;
UPDATE renderjob SET rendertype='cache'    WHERE `name`  LIKE '% cache %'     AND rendertype!='cache'   AND project_done=0 AND id > 200000 ;
UPDATE renderjob SET rendertype='sim'      WHERE `name`  LIKE '%Houdini_sim%' AND rendertype!='sim'     AND project_done=0 AND id > 200000 ;
UPDATE renderjob SET rendertype='movie'    WHERE (`name` LIKE '%rvio%')       AND rendertype!='movie'   AND project_done=0 AND id > 200000 ;

UPDATE renderjob
SET    rendertype = 'comp'
WHERE  id > 200000
       AND project_done = 0
       AND rendertype NOT IN ('comp', 'denoise')
       AND ( `name` LIKE '%_comp%'
              OR `name` LIKE '%(nuke%'
              OR `name` LIKE '%_cleanup_%' );

UPDATE renderjob
SET    rendertype = 'houdini'
WHERE  id > 200000
       AND project_done = 0
       AND rendertype != 'houdini'
       AND ( `name` LIKE '%houdini%'
              OR `name` LIKE '%Aurora Borealis%'
              OR `name` LIKE 'snot%'
              OR `name` LIKE '%mantra%' )
       AND `name` NOT LIKE '%test%';