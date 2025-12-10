import unittest
import logging
from unittest.mock import MagicMock

from relay_commander.redis_wrapper import RedisWrapper


class TestRedis(unittest.TestCase):

    def setUp(self):
        self.redis = RedisWrapper('localhost', 6379, 'test', 'test')

    def test_format_key_name(self):
        formatted_key = 'ld:test:test:features'
        self.assertEqual(formatted_key, self.redis._format_key_name())

    def test_format_key_name_custom_format(self):
        # Test custom key format with client_id (Disney's use case)
        redis = RedisWrapper(
            'localhost', 
            6379, 
            'test-project', 
            'production',
            key_format='{env}-{client_id}:features',
            client_id='abc123def456'
        )
        formatted_key = 'production-abc123def456:features'
        self.assertEqual(formatted_key, redis._format_key_name())

    def test_format_key_name_custom_format_with_project(self):
        # Test custom format using project_key and environment_key
        redis = RedisWrapper(
            'localhost', 
            6379, 
            'my-project', 
            'staging',
            key_format='custom:{project_key}:{environment_key}:flags'
        )
        formatted_key = 'custom:my-project:staging:flags'
        self.assertEqual(formatted_key, redis._format_key_name())

    def test_get_flag_record(self):
        # test unknown flag key raises exception
        with self.assertRaises(Exception):
            self.redis.get_flag_record('test')

    def test_connection_string_parser(self):
        # single box, default port
        hosts = self.redis.connection_string_parser('localhost')

        self.assertEqual(len(hosts), 1)

        for host in hosts:
            self.assertEqual(host.host, 'localhost')
            self.assertEqual(host.port, 6379)

        # single box with comma, default port
        hosts = self.redis.connection_string_parser('localhost,')

        self.assertEqual(len(hosts), 1)

        for host in hosts:
            self.assertEqual(host.host, 'localhost')
            self.assertEqual(host.port, 6379)

        # single box, other port
        hosts = self.redis.connection_string_parser('localhost:6231')

        self.assertEqual(len(hosts), 1)

        for host in hosts:
            self.assertEqual(host.host, 'localhost')
            self.assertEqual(host.port, 6231)

        # single box with comma, other port
        hosts = self.redis.connection_string_parser('localhost:6231,')

        self.assertEqual(len(hosts), 1)

        for host in hosts:
            self.assertEqual(host.host, 'localhost')
            self.assertEqual(host.port, 6231)

        # multi box, default port
        hosts = self.redis.connection_string_parser('localhost,localhost')

        self.assertEqual(len(hosts), 2)

        for host in hosts:
            self.assertEqual(host.host, 'localhost')
            self.assertEqual(host.port, 6379)

        # multi box, other port
        hosts = self.redis.connection_string_parser('localhost:6211,localhost:6211')

        self.assertEqual(len(hosts), 2)

        for host in hosts:
            self.assertEqual(host.host, 'localhost')
            self.assertEqual(host.port, 6211)

        # complete mix
        hosts = self.redis.connection_string_parser('localhost, localhost:6379, localhost:4321, localhost,')

        self.assertEqual(len(hosts), 4)

        for host in hosts:
            self.assertEqual(host.host, 'localhost')

        self.assertEqual(hosts[0].port, 6379)
        self.assertEqual(hosts[1].port, 6379)
        self.assertEqual(hosts[2].port, 4321)
        self.assertEqual(hosts[3].port, 6379)
