UPDATE renderjob SET rendertype='';
UPDATE renderjob SET rendertype='denoise' WHERE NAME LIKE '%denoise%';
UPDATE renderjob SET rendertype='comp' WHERE NAME LIKE '%_comp%' OR NAME LIKE '%(nuke%' OR NAME LIKE '%_cleanup_%' AND rendertype='';
UPDATE renderjob SET rendertype='render_extra' WHERE NAME LIKE '%lxo%'; /* odd toonrender */
UPDATE renderjob SET rendertype='command', software='' WHERE `name` LIKE '%(qshot%' ;
UPDATE renderjob SET rendertype='ass' WHERE `name` LIKE '%(ass%' ;
UPDATE renderjob SET rendertype='cache' WHERE `name` LIKE '% cache %' ;
UPDATE renderjob SET rendertype='sim' WHERE `name` LIKE '%Houdini_sim%' ;

UPDATE renderjob SET rendertype='movie' 
	WHERE `name` LIKE '%(rvio%' OR NAME LIKE '%qshot_batch_rvio%';
	
UPDATE renderjob SET rendertype='houdini' 
	WHERE `name` LIKE ('%houdini%' OR NAME LIKE '%Aurora Borealis%' OR NAME LIKE 'snot%' OR NAME LIKE '%mantra%')
	 AND `name` NOT LIKE '%test%';
	 
/* command */
UPDATE renderjob SET rendertype='command'
  WHERE `name` LIKE '% move%' 
        OR NAME LIKE 'cmdline%' 
        OR NAME LIKE ' mkdir%' 
        OR NAME LIKE 'Python%' 
        OR NAME LIKE 'Command%' 
        OR NAME LIKE 'cache test %' 
        OR NAME LIKE 'cmdrange %' 
        OR NAME LIKE 'Decrypt Stage %' 
        OR NAME LIKE 'pyCmdline %' 
        OR NAME LIKE 'cmdrange %' 
        OR NAME LIKE 'healthCheck_%' 
        OR NAME LIKE 'LS TEST %' 
        OR NAME LIKE 'sphere.ma%' 
        OR NAME LIKE 'echoTEST %' 
        OR NAME LIKE 'qtex %' 
        OR NAME LIKE 'Reboot %' 
        OR NAME LIKE 'echoTEST %' 
        OR NAME LIKE 'jojo_test' 
        OR NAME LIKE 'JOPS TEST%' 
        OR NAME LIKE 'echoTEST %'; 
 
# --------------------------------------------------------------------------- 
# STILL
UPDATE renderjob SET rendertype='render_still' 
	WHERE (NAME LIKE '%frame middle%' 
	    OR NAME LIKE '%frame first%'
	    OR NAME LIKE '%frame last%'
	    OR NAME LIKE '% still %'
	    OR NAME LIKE '% still %arnold%' 
	    OR NAME LIKE '%highres still%arnold%')
	   AND rendertype='';
	   
# --------------------------------------------------------------------------- 
# PREVIEW
UPDATE renderjob SET rendertype='render_preview' 
	WHERE `name` LIKE '% preview %'
		AND `name` NOT LIKE '%test%'
		AND rendertype='';

	   
# --------------------------------------------------------------------------- 
# MAIN
UPDATE renderjob SET rendertype = 'render_main' 
WHERE  (     `name` LIKE '% main %' 
         AND `name` NOT LIKE '%test%' 
         AND `name` NOT LIKE '%preview%' 
         AND `name` NOT LIKE '%main main%') 
        OR ( `name` LIKE 'knutsen: q%.%_s% -  (arnold%' 
              OR `name` LIKE '%_light_%' ) 
           AND rendertype = ''; 
	
		
# --------------------------------------------------------------------------- 
# TEST
UPDATE renderjob  SET rendertype = 'render_test' WHERE NAME='test%';

UPDATE renderjob  SET rendertype = 'render_test' 
WHERE  ( NAME LIKE '%test%' 
          OR NAME LIKE '%benchmark%' 
          OR NAME LIKE '%bechmark%' 
          OR NAME LIKE '%horehelvete%' ) 
       AND ( NAME LIKE '%arnold%'  
              OR NAME LIKE '%redshift%'
              OR NAME LIKE '%houdini%'
              OR NAME LIKE '%mantra%'
	      OR NAME LIKE '%blender_farm_%' ) 
       AND rendertype = '';

UPDATE renderjob SET rendertype='render_extra' 
	WHERE (NAME LIKE '% bg %arnold%' 
	    OR NAME LIKE '% fg %arnold%'
	    OR NAME LIKE '%custom%arnold%'
	    OR NAME LIKE '%fix%arnold%'
	    OR NAME LIKE '%cloud%arnold%'
	    OR NAME LIKE '%fx_%arnold%'	   
	    OR NAME LIKE '%whitewater%arnold%'
	    OR NAME LIKE '% fog%arnold%'
	    OR NAME LIKE '% bg_fog%arnold%'
	    OR NAME LIKE '% ID_light%arnold%'
	    OR NAME LIKE '% refraction_light%arnold%'
	    OR NAME LIKE '% RGBLights%arnold%'
	    OR NAME LIKE '% xRay%arnold%'    
	    OR NAME LIKE '%infographics%arnold%'
	    OR NAME LIKE '%info_graphics%arnold%'
	    OR NAME LIKE '%volume%arnold%'
	    OR NAME LIKE '%shadow %arnold%'
	    OR NAME LIKE '%shadow_%arnold%'
	    OR NAME LIKE '%shadow_%arnold%'
	    OR NAME LIKE '% bg_%arnold%'
	    OR NAME LIKE '%spray %arnold%'
	    OR NAME LIKE '%redshift,%'
	    )
	AND rendertype='';
# --------------------------------------------------------------------------- 
# OTHERS

UPDATE renderjob SET rendertype='render' 
	WHERE (NAME LIKE '%(arnold%' 
	    OR NAME LIKE '%(houdini%'
	    OR NAME LIKE '%(redshift%'
	    OR NAME LIKE '%(mantra%')
	     AND rendertype='';

SELECT * FROM renderjob WHERE rendertype=''


