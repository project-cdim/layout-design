# Copyright (C) 2026 NEC Corporation.
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
#  under the License.
"""Module to test configuration_manager_consumer"""

import os
import time

import pytest
import requests
from pytest_httpserver import HTTPServer

from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.configuration_manager_consumer import RequestConfigurationManager
from common.logger import Logger

CONFIGURATION_URI = "http://localhost:8001/cdim/api/v1"
INTERVAL = 2
MAX_COUNT = 4


@pytest.fixture(scope="session")
def httpserver_listen_address():
    """method to set host and port of dummy server"""
    return "localhost", 8001


class TestRequestConfigurationManager:
    """test class for RequestConfigurationManager"""

    @pytest.fixture
    def setup(self):
        os.environ["NO_PROXY"] = "localhost"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    @pytest.fixture
    def connect_error_configuration(self):
        os.environ["NO_PROXY"] = "192.168.128.100"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal_layoutdesign_mgr_mis_configuration.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    def test_get_resources_normal_case_resource_group_id_specified(self, httpserver: HTTPServer, setup):
        test_timeout = 5
        test_resource_group_id = "123"
        test_configuration_manager_consumer = RequestConfigurationManager(
            self.test_logger,
            CONFIGURATION_URI,
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/resources",
            method="GET",
        ).respond_with_json({"count": "1", "resources": [{"device": {"deviceID": "aaa"}}]})
        resp = test_configuration_manager_consumer.get_resources(test_resource_group_id)
        resp_json = resp.json()
        assert resp.status_code == 200
        assert resp_json["count"] == "1"
        assert resp_json["resources"][0]["device"]["deviceID"] == "aaa"

    def test_get_resources_normal_case_resource_group_id_is_none(self, httpserver: HTTPServer, setup):
        test_timeout = 5
        test_resource_group_id = None
        test_configuration_manager_consumer = RequestConfigurationManager(
            self.test_logger,
            CONFIGURATION_URI,
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/resources",
            method="GET",
        ).respond_with_json({"count": "1", "resources": [{"device": {"deviceID": "aaa"}}]})
        resp = test_configuration_manager_consumer.get_resources(test_resource_group_id)
        resp_json = resp.json()
        assert resp.status_code == 200
        assert resp_json["count"] == "1"
        assert resp_json["resources"][0]["device"]["deviceID"] == "aaa"

    def test_get_resources_connection_error_wrong_destination(
        self, httpserver: HTTPServer, connect_error_configuration
    ):
        test_timeout = 1
        test_configuration_manager_consumer = RequestConfigurationManager(
            self.test_logger,
            "http://192.168.128.100:8001/cdim/api/v1",
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/resources",
            method="GET",
        ).respond_with_json({"count": "1", "resources": [{"device": {"deviceID": "aaa"}}]})

        with pytest.raises(requests.exceptions.ConnectionError):
            test_configuration_manager_consumer.get_resources()

    def test_get_resources_error_case_no_response_returned_by_timeout_value(self, httpserver: HTTPServer, setup):
        def sleeping(request):  # pylint: disable=W0613
            time.sleep(2)

        httpserver.expect_request(
            "/cdim/api/v1/resources",
            method="GET",
        ).respond_with_handler(sleeping)

        test_timeout = 1
        test_configuration_manager_consumer = RequestConfigurationManager(
            self.test_logger,
            CONFIGURATION_URI,
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )

        with pytest.raises(requests.exceptions.ReadTimeout):
            test_configuration_manager_consumer.get_resources()

    def test_get_nodes_normal_case(self, httpserver: HTTPServer, setup):
        test_timeout = 5
        test_configuration_manager_consumer = RequestConfigurationManager(
            self.test_logger,
            CONFIGURATION_URI,
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/nodes",
            method="GET",
        ).respond_with_json({"count": "1", "nodes": [{"id": "1"}]})
        resp = test_configuration_manager_consumer.get_nodes()
        resp_json = resp.json()
        assert resp.status_code == 200
        assert resp_json["count"] == "1"
        assert resp_json["nodes"][0]["id"] == "1"

    def test_get_nodes_connection_error_wrong_destination(self, httpserver: HTTPServer, connect_error_configuration):
        test_timeout = 1
        test_configuration_manager_consumer = RequestConfigurationManager(
            self.test_logger,
            "http://192.168.128.100:8001/cdim/api/v1",
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/nodes",
            method="GET",
        ).respond_with_json({"count": "1", "nodes": [{"id": "1"}]})

        with pytest.raises(requests.exceptions.ConnectionError):
            test_configuration_manager_consumer.get_nodes()

    def test_get_nodes_error_case_no_response_returned_by_timeout_value(self, httpserver: HTTPServer, setup):
        def sleeping(request):  # pylint: disable=W0613
            time.sleep(2)

        httpserver.expect_request(
            "/cdim/api/v1/nodes",
            method="GET",
        ).respond_with_handler(sleeping)

        test_timeout = 1
        test_configuration_manager_consumer = RequestConfigurationManager(
            self.test_logger,
            CONFIGURATION_URI,
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )

        with pytest.raises(requests.exceptions.ReadTimeout):
            test_configuration_manager_consumer.get_nodes()
