from projectpaths_template import *

tpl['config']         = Entry('', 'project')
tpl['asset']          = Entry('self.projectdir', 'project')
tpl['documents']      = Entry('', 'project')
tpl['dailies']        = Entry('', 'project')

#
tpl['editorial']      = Entry('pung', 'project')
tpl['animatic']       = Entry('', 'project')
tpl['storyboard']     = Entry('', 'project')
tpl['element']        = Entry('', 'project')
tpl['footage']        = Entry('self.projectdir/scenes', 'project')
tpl['online']         = Entry('', 'project')
tpl['preproduction']  = Entry('', 'project')
tpl['promotion']      = Entry('', 'project')
tpl['publish']        = Entry('', 'project')
tpl['transfer']       = Entry('', 'project')

# -----------------------------------------------------------------------------
# seq/shot
tpl['seqdir'] = Entry('self.footage/SEQ_SEQTITLE', 'sequence')
tpl['shotdir'] = Entry('self.seqdir', 'shot')

# ------------------------------------------------------------------------------

# editorial
##edit_project_reel = 'self.editorial / projects / SEQ / SEQ. + edit_app_ext'
tpl['editproject_sequence'] = Entry('', 'editorial')


# audio
tpl['audiodir']       = Entry('', ('sequence', 'editorial'))
tpl['audio_sequence'] = Entry('', ('sequence', 'editorial'))
tpl['audio_shot']     = Entry('', ('sequence', 'editorial'))

# render etc
tpl['outputdir']               = Entry('self.projectdir/output', 'render')
tpl['outputdir_sequence']      = Entry('self.projectdir/SEQ', 'render')
tpl['outputdir_shotroot']      = Entry('self.outputdir_sequence/SHOT/STEP/VERSION', 'render')
tpl['image_sequence']          = Entry('self.outputdir_shotroot/BBB_SEQ_SHOT_STEP_VERSION.0001.jpg', ('shot', 'editorial'))
tpl['image_sequence_block']    = Entry('', 'render')#, func=lambda x: x.replace('/
tpl['image_sequence_anim']     = Entry(tpl['image_sequence'].replace('STEP','ANIM'), ('sequence', 'editorial'))
tpl['image_sequence_tech']     = Entry(tpl['image_sequence'].replace('STEP','TECH'), ('sequence', 'editorial'))
tpl['image_sequence_light']    = Entry('', 'render')
tpl['image_sequence_render']   = Entry(tpl['image_sequence'].replace('STEP','RENDER'), 'render')
tpl['image_sequence_comp']     = Entry(tpl['image_sequence'].replace('STEP','COMP'), 'render')

tpl['playblast_temp']          = Entry('', 'shot')

tpl['movie_sequence'] = Entry('', 'render')
tpl['movie_shot']     = Entry('self.outputdir_shotroot/BBB_SEQ_SHOT_STEP_VERSION.0001.mov', ('shot', 'editorial'))


# ------------------------------------------------------------------------------
# publish, thumbnails, etc

# thumbnails
# Some pipeline steps may have differently named thumbnails.
# Animatic thumbnails are named seq_framenum.ext as animatic shots havent been named yet.
tpl['thumbnail_animatic'] = Entry('self.publish / thumbnails / SIZE / SEQ_animatic.[sep_num_ext_animatic]', 'publish')
tpl['thumbnail']      = Entry('self.publish / thumbnails / SIZE / SHOT_STEP.[thumbnail_format]', 'publish')

# publish
tpl['xmldir']         = Entry('self.publish / xml', 'publish')
tpl['xmlfile']        = Entry('self.publish / xml / SEQ.xml', 'publish')
tpl['xml']            = Entry('self.publish / xml / SEQ.xml', 'publish')
tpl['csv']            = Entry('self.publish / shotgun  / SEQ.csv', 'publish')
tpl['history']        = Entry('self.publish / history', 'publish')
tpl['maya_cache_dir'] = Entry('self.publish / maya', 'publish')
tpl['maya_cache_file']= Entry('self.publish / maya / SEQ.py', 'publish')