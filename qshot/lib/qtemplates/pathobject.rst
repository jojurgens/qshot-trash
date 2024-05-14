``PathTemplate.output()``
--------------------------------

		**Template:**
		``@output_versiondir/@outputfile_bare``

		**Full template:**
		``'{rootdir}/{type}/{step}/{seq}/{shot}/{layer}/{version}/{shot}-{step}-{layer}-{version}-{extra}-{aov}-{eye}.{frame}.{ext}'``

		**Example:** ``N:/sabeltann2/feature/output/render/q059.0/q059.0_s001.0/BG/v001/q059.0_s001.0-render-BG-v001.01001.jpg``

		Full path to output (version) files, including file name. This is normally for
		image sequences that are saved to the project's output folder. To access purged
		render output folders, replace the ``rootdir`` argument with the path to the
		purgatory location.
		::

		   >>> tpl = PathTemplate(projectdir='N:/sabeltann2/feature', shot='q059.0_s001.0')
		   >>> tpl.output(step='render', frame=1001, layer='BG')
		   Qpath('N:/sabeltann2/feature/output/render/q059.0/q059.0_s001.0/BG/v001/q059.0_s001.0-render-BG-v001.01001.jpg')

		   >>> tpl.output(rootdir='//foo', step='render', frame=1001, layer='BG', aov='AMB', ext='exr')
		   Qpath('//foo/output/render/q059.0/q059.0_s001.0/BG/v001/q059.0_s001.0-render-BG-v001-AMB.01001.exr')

		To get only the path to the output folder, call with ``folder=True``. To
		get the filename only, call with ``filename=True``. Alternatively, use
		the `parent` and ``name`` properties on the ``Qpath`` object that is
		returned. Note that in both cases, filename is returned as string, not a
		``Qpath`` object. ::

		   >>> tpl.output(step='render', frame=1001, layer='BG', folder=True)
		   Qpath('N:/sabeltann2/feature/output/render/q059.0/q059.0_s001.0/BG/v001')

		   >>> tpl.output(step='render', frame=1001, layer='BG', filename=True)
		   'q059.0_s001.0-render-BG-v001.01001.jpg'

		There are equivalent methods for cache files output saved to the `cache` folder.
		We still need support for mov output.

		Some arguments have semi-sensible defaults that work with the Qvisten folder structure:

		* ``seq``: Automatically extracted from the ``shot`` argument when not provided
		  (assumes shot names to be ``<seqname>_<shot>``).
		* ``main``: Defaults to ``main``, which is used on most none-render steps,
		  such as playblast, cache/fx steps and comp.
		* ``version``: Defaults to ``'v001'``. For `some` steps, its should be safe to
		  always use ``'latest'``. Version names may be passed as int or as str.
		* ``frame``: Defaults to `'%05d'``. If an int is passed, this is automatically
		  padded with 5.

		Some silly hacks are currently used to add redundant ``aov='beauty'`` to
		layout, block and anim steps, since that is what is used on Full Gass
		and Sabeltann 2.
		::

		   >>> tpl.output(step='anim', frame=1001, filename=True)
		   'q059.0_s001.0-render-BG-v001-AMB.01001.exr'