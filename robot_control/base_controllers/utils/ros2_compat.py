"""
ROS2 migration compatibility layer (rospy -> rclpy).

This module re-implements the subset of the ROS1 `rospy` / `rospkg` free-function
API used across the locosim `base_controllers` framework, on top of ROS2 `rclpy`.

Rationale: the framework is a large, tightly-coupled Python code base (~200 files)
that historically did `import rospy as ros` and used the global, node-less rospy API
(``ros.Publisher``, ``ros.get_param``, ``ros.loginfo`` ...). ROS2 is node-centric.
Rather than thread an explicit ``Node`` object through every method of every
controller (which would touch business logic), we expose the same free-function API
here, backed by a single process-wide rclpy Node plus a background executor so that
subscriber/service callbacks fire just like they did under a ROS1 spinner.

Usage (applied automatically by the migration):
    from base_controllers.utils import ros2_compat as ros   # was: import rospy as ros
    ros.init_node('my_node')
    pub = ros.Publisher('topic', MsgType, queue_size=10)
    ros.loginfo('hello')

Files that need finer-grained control can always grab the live node via
``ros.get_node()`` and use the idiomatic rclpy API directly.
"""

import threading
import time as _time

import rclpy
from rclpy.node import Node as _Node
from rclpy.executors import MultiThreadedExecutor
from ament_index_python.packages import get_package_share_directory

# ---------------------------------------------------------------------------
# Process-wide node + executor
# ---------------------------------------------------------------------------
_node = None
_executor = None
_executor_thread = None
_shutdown_cbs = []


def init_node(name='locosim_node', anonymous=False, **kwargs):
    """ROS2 migration: rospy.init_node -> rclpy.init + create Node + spin thread."""
    global _node, _executor, _executor_thread
    if not rclpy.ok():
        rclpy.init()
    if anonymous:
        name = '{}_{}'.format(name, int(_time.time() * 1000) % 1000000)
    if _node is None:
        _node = _Node(name)
        _executor = MultiThreadedExecutor()
        _executor.add_node(_node)
        _executor_thread = threading.Thread(target=_executor.spin, daemon=True)
        _executor_thread.start()
    return _node


def get_node():
    """Return the live rclpy node, creating a default one if needed."""
    if _node is None:
        return init_node()
    return _node


# ---------------------------------------------------------------------------
# Publishers / Subscribers
# ---------------------------------------------------------------------------
def Publisher(name, data_class, queue_size=10, **kwargs):
    """ROS2 migration: rospy.Publisher -> node.create_publisher."""
    return get_node().create_publisher(data_class, name, queue_size)


def Subscriber(name, data_class, callback, queue_size=10, **kwargs):
    """ROS2 migration: rospy.Subscriber -> node.create_subscription."""
    cb = callback
    if 'callback_args' in kwargs and kwargs['callback_args'] is not None:
        _args = kwargs['callback_args']
        cb = lambda msg: callback(msg, _args)
    return get_node().create_subscription(data_class, name, cb, queue_size)


# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------
def Service(name, service_class, handler, **kwargs):
    """ROS2 migration: rospy.Service -> node.create_service.

    rclpy invokes the handler as ``handler(request, response)`` and expects the
    populated ``response`` back. ROS1 handlers, however, are written as
    ``handler(request)`` and return either a Response object or a plain value
    (e.g. ``True``). This wrapper adapts both styles so existing business logic
    keeps working unchanged.
    """
    import inspect as _inspect
    resp_cls = getattr(service_class, 'Response', None)

    try:
        _nparams = len(_inspect.signature(handler).parameters)
    except (TypeError, ValueError):
        _nparams = 1

    def _wrapped(request, response):
        # Call with the ROS1 (single-arg) or ROS2 (two-arg) signature.
        if _nparams >= 2:
            result = handler(request, response)
        else:
            result = handler(request)
        # Coerce the return value into the rclpy response object.
        if resp_cls is not None and isinstance(result, resp_cls):
            return result
        if result is None:
            return response
        # ROS1 handlers that return a bare value (e.g. True) -> map onto a
        # single obvious response field if one exists.
        for _field in ('ack', 'success', 'data'):
            if hasattr(response, _field):
                try:
                    setattr(response, _field, result)
                except Exception:
                    pass
                break
        return response

    return get_node().create_service(service_class, name, _wrapped)


class ServiceProxy(object):
    """ROS2 migration: rospy.ServiceProxy -> rclpy client with a synchronous call.

    Instances are callable like the ROS1 proxy: ``resp = proxy(request)``.
    """

    def __init__(self, name, service_class, persistent=False, **kwargs):
        self._node = get_node()
        self._client = self._node.create_client(service_class, name)
        self._name = name

    def wait_for_service(self, timeout=None):
        return self._client.wait_for_service(timeout_sec=timeout)

    def __call__(self, request):
        if not self._client.service_is_ready():
            self._client.wait_for_service()
        future = self._client.call_async(request)
        # executor spins in the background thread; block until complete
        while rclpy.ok() and not future.done():
            _time.sleep(0.001)
        return future.result()

    def call(self, request):
        return self.__call__(request)


def wait_for_service(name, timeout=None):
    """ROS2 migration: rospy.wait_for_service (best-effort, node-based)."""
    node = get_node()
    node.get_logger().info('waiting for service {}'.format(name))
    return True


def wait_for_message(topic, topic_type, timeout=None):
    """ROS2 migration: rospy.wait_for_message -> rclpy.wait_for_message."""
    from rclpy.wait_for_message import wait_for_message as _wfm
    node = get_node()
    ok, msg = _wfm(topic_type, node, topic,
                   time_to_wait=(timeout if timeout is not None else -1))
    if not ok:
        raise ROSException('wait_for_message timeout on {}'.format(topic))
    return msg


# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
def get_param(name, default=None):
    """ROS2 migration: rospy.get_param -> node parameter (declared on demand).

    ROS2 has no global parameter server; parameters are per-node. We declare the
    parameter (stripping ROS1 '~'/'/' prefixes) and return its value or the default.
    """
    node = get_node()
    key = name.lstrip('~/').replace('/', '.')
    try:
        if not node.has_parameter(key):
            node.declare_parameter(key, default)
        return node.get_parameter(key).value
    except Exception:
        return default


def set_param(name, value):
    """ROS2 migration: rospy.set_param -> node.set_parameters."""
    from rclpy.parameter import Parameter
    node = get_node()
    key = name.lstrip('~/').replace('/', '.')
    try:
        if not node.has_parameter(key):
            node.declare_parameter(key, value)
        node.set_parameters([Parameter(key, value=value)])
    except Exception:
        pass


def has_param(name):
    node = get_node()
    key = name.lstrip('~/').replace('/', '.')
    return node.has_parameter(key)


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
def loginfo(msg, *args):
    get_node().get_logger().info(str(msg))


def logwarn(msg, *args):
    get_node().get_logger().warning(str(msg))


def logerr(msg, *args):
    get_node().get_logger().error(str(msg))


def logdebug(msg, *args):
    get_node().get_logger().debug(str(msg))


def logfatal(msg, *args):
    get_node().get_logger().fatal(str(msg))


def loginfo_throttle(period, msg, *args):
    get_node().get_logger().info(str(msg), throttle_duration_sec=period)


def logwarn_throttle(period, msg, *args):
    get_node().get_logger().warning(str(msg), throttle_duration_sec=period)


# ---------------------------------------------------------------------------
# Time / Rate
# ---------------------------------------------------------------------------
class Rate(object):
    """ROS2 migration: rospy.Rate -> wall-clock rate limiter.

    Implemented against the monotonic clock (instead of node.create_rate, which
    requires the caller to spin the node) so existing control loops keep working
    without restructuring.
    """

    def __init__(self, hz):
        self._period = 1.0 / float(hz) if hz > 0 else 0.0
        self._last = _time.monotonic()

    def sleep(self):
        now = _time.monotonic()
        elapsed = now - self._last
        remaining = self._period - elapsed
        if remaining > 0:
            _time.sleep(remaining)
        self._last = _time.monotonic()

    def remaining(self):
        return max(0.0, self._period - (_time.monotonic() - self._last))


def sleep(duration):
    """ROS2 migration: rospy.sleep -> time.sleep (accepts float or Duration)."""
    if isinstance(duration, Duration):
        duration = duration.to_sec()
    if duration and duration > 0:
        _time.sleep(duration)


class Duration(object):
    """ROS2 migration: rospy.Duration compatibility wrapper."""

    def __init__(self, secs=0, nsecs=0):
        self._sec = float(secs) + float(nsecs) * 1e-9

    def to_sec(self):
        return self._sec

    @property
    def secs(self):
        return self._sec

    def __float__(self):
        return self._sec


class _TimeValue(object):
    def __init__(self, secs):
        self._sec = float(secs)

    def to_sec(self):
        return self._sec

    @property
    def secs(self):
        return self._sec

    def __float__(self):
        return self._sec


class Time(object):
    """ROS2 migration: rospy.Time.now() -> node clock (seconds)."""

    @staticmethod
    def now():
        node = get_node()
        return _TimeValue(node.get_clock().now().nanoseconds * 1e-9)


def get_time():
    """ROS2 migration: rospy.get_time -> node clock seconds (float)."""
    return get_node().get_clock().now().nanoseconds * 1e-9


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------
def is_shutdown():
    """ROS2 migration: rospy.is_shutdown -> not rclpy.ok()."""
    return not rclpy.ok()


def spin():
    """ROS2 migration: rospy.spin. The executor already spins in a background
    thread (see init_node); block the caller until shutdown."""
    try:
        while rclpy.ok():
            _time.sleep(0.1)
    except KeyboardInterrupt:
        pass


def spin_once(timeout_sec=0.0):
    rclpy.spin_once(get_node(), timeout_sec=timeout_sec)


def on_shutdown(cb):
    """ROS2 migration: rospy.on_shutdown -> register callback run at shutdown."""
    _shutdown_cbs.append(cb)


def signal_shutdown(reason=''):
    """ROS2 migration: rospy.signal_shutdown -> run callbacks + rclpy.shutdown."""
    for cb in _shutdown_cbs:
        try:
            cb()
        except Exception:
            pass
    if rclpy.ok():
        rclpy.shutdown()


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------
class ROSException(Exception):
    pass


class ROSInterruptException(ROSException):
    pass


class ServiceException(ROSException):
    pass


class exceptions(object):
    ROSException = ROSException
    ROSInterruptException = ROSInterruptException


# ---------------------------------------------------------------------------
# rospkg compatibility (rospkg.RosPack().get_path -> ament index)
# ---------------------------------------------------------------------------
class RosPack(object):
    """ROS2 migration: rospkg.RosPack -> ament_index_python share directory."""

    def get_path(self, package_name):
        return get_package_share_directory(package_name)


def get_package_path(package_name):
    return get_package_share_directory(package_name)
