def projectpaths(args):
	'''Returns default path configuration for project directory'''
	return {
		    'default':{
		        'variables': [('projectdir', args['projectdir'])],
		        'paths':dict(
		            projectdir     = '{{projectdir}}',
		            config         = '{{projectdir}}/.config',
		            asset          = '{{projectdir}}/asset',
		            animatic       = '{{projectdir}}/animatic',
		            documents      = '{{projectdir}}/documents',
		            dailies        = '{{projectdir}}/dailies',
		            dailies_default= '{{projectdir}}/dailies/%s' % today,
		            edit           = '{{projectdir}}/edit',
		            element        = '{{projectdir}}/element',
		            footage        = '{{projectdir}}/footage',
		            online         = '{{projectdir}}/online',
		            preproduction  = '{{projectdir}}/preproduction',
		            promotion      = '{{projectdir}}/promotion_presentation',
		            storyboard     = '{{projectdir}}/animatic/storyboard',
		            transfer       = '{{projectdir}}/transfer',
		        ),
		        'svn': ['asset', 'footage']
		    }
		}

def editpaths(**args):
	'''Returns default path configuration for edit directory (Premiere/FinalCut etc)'''
	args['edit_app_ext'] = args.pop('editproject_ext') # backw comp
	edit_app_ext, movie_format, thumbnail_format = \
	    args['edit_app_ext'], args['movie_format'], args['thumbnail_format']
	framenum, imseq_separator, imseq_format = \
	    args['framenum'], args['imseq_separator'], args['imseq_format']


	templates = {
		    'default':{
		        'variables': (
		            #('projectdir',   args['projectdir']),
		            ('editdir',      args['projectdir'] + "/editorial"),
		            ('shotname',    args['shotname']),
		            ('step',         args['step']),
		            ('seqname',args['seqname'])),

		        'paths':dict(
		            #editdir        = "{{editdir}}",
		            root           = "{{editdir}}",
		            audio          = "{{editdir}} / footage / {{seqname}} / audio / {{seqname}}.wav",
		            edit_project   = "{{editdir}} / projects / {{seqname}} / {{seqname}}." + edit_app_ext,

		            # todo: This should have a getter that checks if file exists and adjusts padding if its wrong
		            image_sequence = ("{{editdir}} / animatic / {{seqname}} / "
		                              "{{seqname}}%s%s.%s" \
		                              % (imseq_separator, framenum, imseq_format)),
		            sequence_movie = "{{editdir}} / footage / sequences / {{step}} / {{seqname}}." + movie_format,
		            shot_movie     = "{{editdir}} / footage / shots / {{seqname}} / {{step}} / {{shotname}}_{{step}}." + movie_format,

		            # Secondary locations lets us define alternative paths if the item doesnt exist in
		            # its default location. The key is the same as the default path's key, with a number added
##		            sequence_movie2= "{{editdir}} / footage / sequences / {{seqname}}." + movie_format,
##		            shot_movie2    = "{{editdir}} / footage / shots / {{seqname}} / {{step}} / {{shotname}}_{{step}}." + movie_format,
##		            shot_movie3    = "{{editdir}} / footage / shots / {{step}} / {{seqname}} / {{shotname}}_{{step}}." + movie_format,
		            thumbnail      = "{{editdir}} / xml / thumbnails / full / {{shotname}}." + thumbnail_format,# check exists

		            xml            = "{{editdir}} / xml  / {{seqname}}.xml",
		            csv            = "{{editdir}} / xml / shotgun  / {{seqname}}.csv",
		            history        = "{{editdir}} / xml / history",

		        ),
		        'svn': ['asset', 'footage']
		    }
		}
	return templates
