"""Exercise the actual worker with inert Kodi effects and bounded test waits."""
from concurrent.futures import Future
from queue import Empty, Queue
import sqlite3
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from check_channel_search_empty import extract


class DatabaseWorker(unittest.TestCase):
    def setUp(self):
        self.log = Mock()
        self.home = Mock()
        environment = dict(Future=Future, Empty=Empty, sqlite3=sqlite3, threading=threading,
                           xbmc=SimpleNamespace(log=self.log, LOGERROR=1, executebuiltin=self.home))
        self.error = extract('source.py', 'DatabaseOperationError', environment, base=RuntimeError)
        # The harness supplies the production exception's semantics without Kodi.
        worker_type = extract('source.py', 'Database', environment,
                              {'eventLoop', '_enqueueDatabaseRequest', '_invokeAndBlockForResult',
                               'initialize', 'close'})
        self.db = worker_type()
        self.db._databaseRequests = Queue()
        self.db._databaseRequestLock = threading.Lock()
        self.db._databaseClosing = False
        self.db._initialize = Mock(return_value=True)
        self.db._close = Mock()
        self.db.conn = Mock()
        self.worker = threading.Thread(target=self.db.eventLoop, daemon=True)
        self.worker.start()
        self.addCleanup(self.stop_worker)

    def stop_worker(self):
        self.db.close()
        self.worker.join(2)
        self.assertFalse(self.worker.is_alive())

    def invoke(self, method, *args):
        result = Future()

        def caller():
            try:
                result.set_result(self.db._invokeAndBlockForResult(method, *args))
            except Exception as error:
                result.set_exception(error)

        threading.Thread(target=caller, daemon=True).start()
        return result

    def test_failed_request_releases_waiter_and_next_request_completes(self):
        def sql_failure():
            raise sqlite3.OperationalError('private provider detail')

        with self.assertRaises(self.error) as result:
            self.invoke(sql_failure).result(2)
        self.assertIsInstance(result.exception.__cause__, sqlite3.OperationalError)
        self.assertEqual(self.invoke(lambda: 'next').result(2), 'next')
        self.db.conn.rollback.assert_called_once()
        self.home.assert_not_called()
        self.assertNotIn('private provider detail', str(self.log.call_args))

    def test_same_function_concurrent_requests_are_distinct_and_close_drains(self):
        gate = threading.Event()
        self.addCleanup(gate.set)

        def request(value):
            if not gate.wait(2):
                raise AssertionError('test gate timed out')
            return value

        results = [self.invoke(request, index) for index in range(8)]
        gate.set()
        self.assertEqual([result.result(2) for result in results], list(range(8)))
        complete = threading.Event()
        queued = Future()
        self.db._enqueueDatabaseRequest(request, None, 'before-close', response=queued)
        self.db.close(complete.set)
        self.assertEqual(queued.result(2), 'before-close')
        self.assertTrue(complete.wait(2))
        with self.assertRaises(self.error):
            self.invoke(request, 'after-close').result(2)

    def test_failed_initialization_reports_false_to_callback(self):
        result = Future()
        def unable_to_initialize(_cancel):
            raise sqlite3.OperationalError('fixture initialization error')
        self.db._initialize = unable_to_initialize
        self.db.initialize(result.set_result)
        self.assertIs(result.result(2), False)


if __name__ == '__main__':
    unittest.main(verbosity=2)
