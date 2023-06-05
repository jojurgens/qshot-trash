import qshot
from .. import config
from .project import Project
from .user import User
if qshot._QPROJECT:
    from .department import Department
    from .position import Role, Position
    from .client import Client
    from .computer import Computer
    from .projectcost import ProjectCost
    from .software import Software, SoftwareAssignment
    from .services import Service, UserService, ProjectService

"""
ALTER TABLE `qshot4_dev`.`role` DROP FOREIGN KEY `Role.created_by_id`, DROP FOREIGN KEY `Role.updated_by_id`, DROP FOREIGN KEY `role_ibfk_1`, DROP FOREIGN KEY `role_ibfk_2`, DROP FOREIGN KEY `role_ibfk_3`, DROP FOREIGN KEY `role_ibfk_4`;
ALTER TABLE `qshot4_dev`.`position` DROP FOREIGN KEY `position_ibfk_1`;
DROP TABLE `qshot4_dev`.`role`;
"""
#
"""
**AssociationProxy**

A descriptor that presents a read/write view of an object attribute.

The :func:`.association_proxy` function is provided as the usual
entrypoint here, though :class:`.AssociationProxy` can be instantiated
and/or subclassed directly.

:param target_collection: Name of the collection we'll proxy to,
  usually created with :func:`.relationship`.

:param attr: Attribute on the collected instances we'll proxy
  for.  For example, given a target collection of [obj1, obj2], a
  list created by this proxy property would look like
  [getattr(obj1, attr), getattr(obj2, attr)]

:param creator: Optional. When new items are added to this proxied
  collection, new instances of the class collected by the target
  collection will be created.  For list and set collections, the
  target class constructor will be called with the 'value' for the
  new instance.  For dict types, two arguments are passed:
  key and value.

  If you want to construct instances differently, supply a 'creator'
  function that takes arguments as above and returns instances.

:param cascade_scalar_deletes: when True, indicates that setting
 the proxied value to ``None``, or deleting it via ``del``, should
 also remove the source object.  Only applies to scalar attributes.
 Normally, removing the proxied target will not remove the proxy
 source, as this object may have other state that is still to be
 kept.

 .. versionadded:: 1.3

 .. seealso::

    :ref:`cascade_scalar_deletes` - complete usage example

:param getset_factory: Optional.  Proxied attribute access is
  automatically handled by routines that get and set values based on
  the `attr` argument for this proxy.

  If you would like to customize this behavior, you may supply a
  `getset_factory` callable that produces a tuple of `getter` and
  `setter` functions.  The factory is called with two arguments, the
  abstract type of the underlying collection and this proxy instance.

:param proxy_factory: Optional.  The type of collection to emulate is
  determined by sniffing the target collection.  If your collection
  type can't be determined by duck typing or you'd like to use a
  different collection implementation, you may supply a factory
  function to produce those collections.  Only applicable to
  non-scalar relationships.

:param proxy_bulk_set: Optional, use with proxy_factory.  See
  the _set() method for details.

:param info: optional, will be assigned to
 :attr:`.AssociationProxy.info` if present.

"""


"""
ALTER TABLE `project` ADD COLUMN `client_id` INT(11) NULL AFTER `path_template`;

"""


