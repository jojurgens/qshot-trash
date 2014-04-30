Submitting Renders
========================

*A quick introduction to Qvisten's Arnold render submit tools.*

There are two ways of submitting Arnold renders:

**The Submit render gui.**
This should only be used on commercials, and for submitting asset turnarounds, etc.

**The Arnold submit script.**
This should be used when rendering shots from Maya scenes that use the Camera Sequencer. It is currently only set up to work with *Rulletrappen*, but can easily be modified to work with other projects. Talk to Jo if you need to do that.

While the arnie submit script offers a lot of flexibility, having to submit everything from Maya's script editor is not ideal. There *will* be a gui eventually, promise.


Usage
***********************
First import the Arnold submit script. ::

    import qrender.submit.submit_arnold_beta as arnie

When submitting, you *must* specify the projectname.::

    arnie.submitShots(projectname='rulletrappen')

Please note that the ``projectname`` argument has been left out of most of the examples below. But you *must* set it, or your renders may end up in the wrong place.


Examples
-----------------------

First of all, execute this: ::
   
    import qrender.submit.submit_arnold_beta as arnie

To submit all shots with default settings from a Maya scene, this is all you need: ::

    arnie.submitShots(projectname='rulletrappen')

Again, don' forget to specify ``projectname``. 

Here's a much more detailed example, Read on to learn what all this means:::

    import qrender.submit.submit_arnold_beta as arnie
    arnie.submitShots(shots[0],
                      projectname='rulletrappen'
                      version = 'testing_schmesting',
                      notes = 'just a silly test',
                      groups = 'arnold_nolic',
                      reservations = 'host.processors=4',
                      env = {
                          'MTOA_VERSION': 'mtoa_0.14.5_2012_24_01',
                          'ARNOLD_LICENSE_HOST': '192.168.110.13',
                          'custom_environment_variable': '1234567890'
                          },
                      package = {'nolicense': True,
                                 'antialias': 1,
                                 'metadata': {'testing': 'is fun'}})

This will submit the first shot in your Maya scene to a folder called 'testing_schmesting'. The render will have a watermark: 

Submitting shots
------------------------
You can submit specific shots by passing a single shot or a list of shots. You must pass the shots as python shotNode objects, which you get by querying the Camera Sequencer.::

    # List shots in scene
    shots = p.sequenceManager(listShots=1)

    # Print shot list indexes
    for i, s in enumerate(shots):
        print i, s

    # Submit a specific shot. Remember that the list indexes 
    # # start at 0
    arnie.submitShots(shots[8],
                      projectname='rulletrappen')

    # Submit multiple shots. note the extra [] around the list
    # of shots to submit
    arnie.submitShots([shots[0],shots[1], shots[4]],
                      projectname='rulletrappen')

You can also submit specific shots by selecting them in the Camera Sequencer: ::

    selectedShots = p.ls(sl=True)
    arnie.submitShots(selectedShots,
                      projectname='rulletrappen')


Versions
-----------------------
By default, versions are auto incremented for each shot. To reuse the latest
(alphabetically) version folder, use ``auto_increment=False``.Note that you may end up rendering to the wrong folder if you do this, so whenever you want to render into an existing folder, it's better to pass the version name explicitely. ::

    arnie.submitShots(shots[0], auto_increment=False)

    # Pass 'version' to render to a specific directory
    arnie.submitShots(shots[0], version='v002')

Output paths
-----------------------
By default, the submitter renders to 
**PROJECT/footage/SEQUENCE/shots/SHOTNAME/output_render**

To specify a different output folder, pass ``render_parentdir``. qSubmit will
use that folder, and add the version folder automatically ::

    arnie.submitShots(shots[0], 
                     render_parentdir='N:/rulletrappen/dailies/2014-01-20')

To figure out WHERE the render will end up, without submitting anything,
use ``get_renderdir()``. You can use the ``auto_increment``, ``render_parentdir``
and ``version`` arguments with this command as well. ::
    
    arnie.get_renderdir()
    # or
    arnie.get_renderdir(render_parentdir='N:/rulletrappen/dailies/2014-01-20',
                        version = 'v0230')

Testing
-----------------------
To test a submit, pass ``test=True``. This does everything except actually submitting the job, and prints the complete contents of the qsubmit object. You can use this to assert that
the submit will work, check that the paths are correct, etc. ::

    arnie.submitShots(shots[0], test=True)


Single Frames
-----------------------
You can submit single frames like this: ::

    # submit single frame. This automatically goes to the dailies folder.
    arnie.submitShots(single_frame='middle')

    # submit single frame of first shot
    arnie.submitShots([shots[0]], single_frame='middle')

    # submit low quality single frame, no license
    arnie.submitShots(single_frame='middle', 
                      package = {'nolicense': True, 'antialias': 1})



Advanced
***********************
You can pass Qube and Arnold specific arguments. 

Qube Arguments
-----------------------
You can pass any Qube argument. To see what they're named, look at the *Job Internals* tab in the Qube gui. ::

     arnie.submitShots(shots[0], 
                       notes='hello', 
                       priority=12)

Typical arguments include...

    ===================== ==============================================
      **priority**        Usually 1 to 50
      **cpus**            Number of cpus to render on
      **groups**          For example *'arnold', 'ass', 'nuke'*
      **reservations**            
    ===================== ==============================================
    
Arnold arguments
.......................
Arnold arguments are passed in the ``package`` dict. These are passed on to the *qArnold.py* script.::


    arnie.submitShots(shots[0],
                      package = {'nolicense': True,
                                 'antialias': 1,
                                 'metadata': {'foo': 'bar'}})

The arguments suppported by qArnold are...

==============   ============  ========================================================
**Flag**         **Default**   **Help**
==============   ============  ========================================================
input            True          Input file (ass)
output           True          Output file (exr/dpx)
camera           True          Which camera to use
antialias        True          Set antialiasing samples
diffuse          True          Set diffuse samples 
threads          True          Set render threads  
version          True          Tell qArnold what version to use. 
nolicense        False         Don't use license. The render will have a watermark.   
png              False         Create a copy of the beauty pass as png
copytexture      False         Copy all textures locally before render starts
copyarchives     False         Copy all render proxies locally before render starts
ignoreoverride   False         Ignore all overrides
plugin           True          Plugins             
listplugins      False         List all plugins    
cleanup          False         Delete .ass file after render is done
bgpass           False         Render the sky environment to a separate file
==============   ============  ========================================================



Environment vairiables
.......................
You can pass environment varaibles through the ``'env'`` dict. These are set automatically by Qube on the machine that does the rendering. Doing this is usually the best way to pass custom aguments to qArnold.py.

The default environment variables that are always passed are:


==============   ============  ========================================================
**Name**         **Default**   **Help**
==============   ============  ========================================================
this             True          Whatever...
that             True          and his brother
==============   ============  ========================================================




Hoobi boobi
========================