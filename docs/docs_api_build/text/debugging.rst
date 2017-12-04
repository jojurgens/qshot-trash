Debugging
===================

Logging
---------------

Qshot has a logging system that is derived from the standard Python logging
library, and which adds a few useful features to the standard Python
logging library. Whereas Qshot uses logging extensively, the other Qvisten
systems primarily use boring old printing. Parts of ``qscripts`` -mainly
the startup scripts - are being converted to use logging, and this ought to
be implemented elsewhere as well.

Logging over Tcp-Ip
...................

When using Qshot logging, all log messages are broadcast so that they can
be displayed in the Qshot log window. This is a very useful gui that shows
all log messages, and provides a code browser in which one can see the
place in the code that each log statement originates from.

Extra log levels
................

Qshot provides two extra log levels, ``NAG`` and ``NAG2``, is addition to
the standard ``DEBUG``, ``INFO`` etc levels.::

Usage
.....

   from qshot.logging import register_logger, get_logname
   LOG = register_logger(get_logname(__file__))
   
   LOG.nag('naggy')
   LOG.debug('debuggy')
   LOG.debug('info-y')



Handling Errors
---------------

**RollBar** is an online error logging error tracking tool, that Qvisten
currently has a subscription to. We can use this to log errors and messages
from any program. Support for other loggers may be added in the future.

All errors that occur in Qshot (when not running inside Maya, Nuke or
similar) are logged automatically. For other systems, we need to decide
which fumctions to track errors on.

Reporting errors with decorators
............................................

In Maya, Rollbar logging is setup by ``global_usersetup.py``, and added to
the main ``qscripts`` namespace, so enabling error tracking on a function is
as simple as this. ::

    from qscripts import catch_errors, report_errors
    
    @catch_errors
    def make_mistake():
        this_function_doesnt_exist()
    
    @report_errors
    def make_mistake2():
        this_function_doesnt_exist()

Using a decorator is the simplest way to accomplish this. The two decorators act slightly 
differently:

 * ``report_errors`` will send the report to RollBar, then raise the exception, so that the script execution fails. 
 * ``catch_errors`` reports the error and prints the exception traceback, then simply returns ``None``. Depending on what the calling code expects, the script may continue running.

When running in a dev environment (*qshot-dev, qscripts-dev,
qscripts-hotfix*, for example) ``catch_errors`` *will* raise all exceptions.
This can be disabled in ``qscripts.config.DEBUG_SETTINGS``, but is not
reccomended.

Manual reporting
......................................

To manually send error info to RollBar, use an instance of the ``ErrorLogger`` class: ::
  
  from qscripts import REPORTER
  try:
     do_things()
  except:
     REPORTER.report_exception()

Note that you can also send info messages to RollBar, which may be useful to -
for example - track how much a certain tool is used. ::

  import os, socket
  from qscripts import REPORTER
  def stuff():
    # ...
    REPORTER.send_message('%s did stuff on %s' % os.getenv('USERNAME','USER'), socket.gethostname())


Error Context
......................................

For more control, use the ``CatchErrorContext`` `context manager <https://pymotw.com/2/contextlib/>`_.
This allows us to specify what the return value should be when a function fails, 
what error message to show, and whether to display a gui dialog or just print the error. ::

   from qscripts import CatchErrorContext

   with CatchErrorContext(message = 'oh darn', 
                          return_value = 123,
                          dialog = True):
      result = foobar()

If the call to ``foobar()`` fails in the above example, the following happens:

 * An error report is sent to Rollbar
 * The exception traceback is printed
 * The given message is disaplayed in a dialog
 * The given ``return_value`` is returned, so that ``result`` is set to *123*


qshot.lib.error_reporting
--------------------------


.. automodule:: qshot.lib.error_reporting
    :members:
    :undoc-members:
    :show-inheritance: