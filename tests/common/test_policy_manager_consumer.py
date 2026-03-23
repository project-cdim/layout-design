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
"""Module to test policy_manager_consumer"""

import os
import time

import pytest
import requests
from pytest_httpserver import HTTPServer

from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.logger import Logger
from common.policy_manager_consumer import RequestPolicyManager

POLICY_URI = "http://localhost:8001/cdim/api/v1"
INTERVAL = 2
MAX_COUNT = 4


@pytest.fixture(scope="session")
def httpserver_listen_address():
    """method to set host and port of dummy server"""
    return "localhost", 8001


class TestRequestPolicyManager:
    """test class for RequestPolicyManager"""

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
    def connect_error_policy(self):
        os.environ["NO_PROXY"] = "192.168.128.100"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal_layoutdesign_mgr_mis_policy.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    def test_get_all_enabled_policy_normal_case(self, httpserver: HTTPServer, setup):
        test_timeout = 5
        test_policy_manager_consumer = RequestPolicyManager(
            self.test_logger,
            POLICY_URI,
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/policies",
            query_string={"category": "all", "enabled": "true"},
            method="GET",
        ).respond_with_json({"count": "1", "policies": [{"policyID": "1"}]})

        resp = test_policy_manager_consumer.get_all_enabled_policy()
        resp_json = resp.json()
        assert resp.status_code == 200
        assert resp_json["count"] == "1"
        assert resp_json["policies"][0]["policyID"] == "1"

    def test_get_all_enabled_policy_connection_error_wrong_destination(
        self, httpserver: HTTPServer, connect_error_policy
    ):
        test_timeout = 1
        test_policy_manager_consumer = RequestPolicyManager(
            self.test_logger,
            "http://192.168.128.100:8001/cdim/api/v1",
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/policies",
            query_string={"category": "all", "enabled": "true"},
            method="GET",
        ).respond_with_json({"count": "1", "policies": [{"policyID": "1"}]})

        try:
            test_policy_manager_consumer.get_all_enabled_policy()
        except requests.exceptions.ConnectionError:
            assert True
        else:
            assert False

    def test_get_all_enabled_policy_error_case_no_response_returned_by_timeout_value(
        self, httpserver: HTTPServer, setup
    ):
        def sleeping(request):
            time.sleep(2)

        test_timeout = 1
        test_policy_manager_consumer = RequestPolicyManager(
            self.test_logger,
            POLICY_URI,
            test_timeout,
            INTERVAL,
            MAX_COUNT,
        )
        httpserver.expect_request(
            "/cdim/api/v1/policies",
            query_string={"category": "all", "enabled": "true"},
            method="GET",
        ).respond_with_handler(sleeping)

        try:
            test_policy_manager_consumer.get_all_enabled_policy()
        except requests.exceptions.ReadTimeout:
            assert True
        else:
            assert False
