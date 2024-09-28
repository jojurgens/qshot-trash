
Qshot Documentation
********************************************************************************

Very incomplete documentation for Qshot developers. A lot of work remains
on this, but at least it's a start if Jo is hit by a bus.



Random info
===========================================================

I'll just write stuff here when I think of it.

* ``qshot.RAISE_HELL``
  This will raise exceptions when running in dev mode (from qshot-dev folder).
  In production, it will just log a warning. This is to catch stuff that shouldn't
  really happen, but where it isn't critical if it does.


Newer Docs
===========================================================

Newer docs of varying quality

* Some is hand written and known to be correct
* Some is ChatGpt with lots of manual editing
* Some is just ChatGP{t spewing out and endless stream of words. At first glance it looks correct, but no guarantees


.. toctree::
   :maxdepth: 1

   /md/index.rst

Old Docs
===========================================================

.. toctree::
   :maxdepth: 4

   toc_sql
   toc_api
   toc_tutorials

Stuff
===========================================================

.. toctree::
   :maxdepth: 4

   toc_modules

Indices and tables
------------------

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`