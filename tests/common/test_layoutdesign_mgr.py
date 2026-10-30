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
"""The package test file for layoutdesign_mgr"""

import os
import time

import pytest
import werkzeug
from pytest_httpserver import HTTPServer

from common.base import BaseDesignEnginePlugin
from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.exceptions import PluginProcessException
from common.layoutdesign_mgr import LayoutDesignMgr
from common.logger import Logger
from common.plugin import Plugin
from common.request_params_enum import RequestParams

test_policy = {
    "count": 2,
    "policies": [
        {
            "policyID": "d8eceb14da",
            "category": "nodeConfigurationPolicy",
            "title": "Constraint conditions related to node configuration constraints",
            "policy": {"hardwareConnectionsLimit": {"cpu": {"maxNum": 5, "minNum": 1}}},
            "enabled": True,
            "registeredDate": "2023-05-10T00:00:00Z",
            "updatedDate": "2023-05-10T00:00:00Z",
        },
        {
            "policyID": "abc10dfaa9",
            "category": "systemOperationPolicy",
            "title": "Constraints regarding the thresholds for resource usage rates calculated "
            "during configuration proposal design",
            "policy": {"useThreshold": {"cpu": {"value": 80, "unit": "percent", "comparison": "lt"}}},
            "enabled": True,
            "registeredDate": "2023-05-10T00:00:00Z",
            "updatedDate": "2023-05-10T00:00:00Z",
        },
    ],
}


@pytest.fixture(scope="session")
def httpserver_listen_address():
    """Method for setting dummy server IP address and port number"""
    return "localhost", 8001


class TestLayoutDesignMgr:
    """In-class method test for LayoutDesignMgr"""

    @pytest.fixture
    def setup(self):
        os.environ["NO_PROXY"] = "localhost"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal_layoutdesign_mgr.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    @pytest.fixture
    def connect_error_design(self):
        os.environ["NO_PROXY"] = "localhost, 192.168.128.100"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal_layoutdesign_mgr_mis_design.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    @pytest.fixture
    def connect_error_policy(self):
        os.environ["NO_PROXY"] = "localhost, 192.168.128.100"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal_layoutdesign_mgr_mis_policy.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    @pytest.fixture
    def connect_error_configuration(self):
        os.environ["NO_PROXY"] = "localhost, 192.168.128.100"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal_layoutdesign_mgr_mis_configuration.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    @pytest.fixture
    def connect_error_request(self):
        os.environ["NO_PROXY"] = "localhost, 192.168.128.100"
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal_layoutdesign_mgr_mis_request.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)

    def test_get_design_normal_case_COMPLETED(self, setup, mocker):
        test_response = {"status": "COMPLETED", "data": "result"}
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_query_params = {}
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
            query_params=test_query_params,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "COMPLETED"
        assert resp_dict["result"]["data"] == "result"

        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] == test_design_id

    def test_get_design_normal_case_IN_PROGRESS(self, setup, mocker):
        test_response = {"status": "IN_PROGRESS", "data": None}
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "IN_PROGRESS"
        assert resp_dict["result"]["data"] is None

        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] == test_design_id

    def test_get_design_normal_case_FAILED(self, setup, mocker):
        test_response = {"status": "FAILED", "data": None}
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "FAILED"
        assert resp_dict["result"]["data"] is None
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] == test_design_id

    def test_get_design_normal_case_none_design_id(self, setup, mocker):
        test_response = {"count": 0, "totalCount": 0, "designs": []}
        test_design_engine = "sample_design_engine_01"
        test_design_id = None
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_all_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["count"] == 0
        assert resp_dict["result"]["designs"] == []
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] is None  # "fields"
        assert mo.call_args[0][2] is None  # "limit"
        assert mo.call_args[0][3] is None  # "offset"
        assert mo.call_args[0][4] is None  # "sort_by"
        assert mo.call_args[0][5] is None  # "order_by"
        assert mo.call_args[0][6] is None  # "status"

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ({"fields": ["design"]}, ["design"]),
            ({"fields": ["design", "conditions"]}, ["design", "conditions"]),
            ({"fields": ["conditions", "procedures"]}, ["conditions", "procedures"]),
            (
                {"fields": ["design", "conditions", "procedures"]},
                ["design", "conditions", "procedures"],
            ),
        ],
    )
    def test_get_design_normal_case_specify_fields(self, setup, mocker, data1, data2):
        test_response = {"status": "COMPLETED", "data": "result"}
        test_design_engine = "sample_design_engine_01"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_all_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin, design_engine=test_design_engine, query_params=data1
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "COMPLETED"
        assert resp_dict["result"]["data"] == "result"
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] == data2  # "fields"
        assert mo.call_args[0][2] is None  # "limit"
        assert mo.call_args[0][3] is None  # "offset"
        assert mo.call_args[0][4] is None  # "sort_by"
        assert mo.call_args[0][5] is None  # "order_by"
        assert mo.call_args[0][6] is None  # "status"

    @pytest.mark.parametrize(
        "limit_data, data2",
        [({"limit": 100}, 100), ({"limit": 1}, 1)],
    )
    def test_get_design_normal_case_specify_limit(self, setup, mocker, limit_data, data2):
        test_response = {"status": "COMPLETED", "data": "result"}
        test_design_engine = "sample_design_engine_01"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_all_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            query_params=limit_data,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "COMPLETED"
        assert resp_dict["result"]["data"] == "result"
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] is None  # "fields"
        assert mo.call_args[0][2] == data2  # "limit"
        assert mo.call_args[0][3] is None  # "offset"
        assert mo.call_args[0][4] is None  # "sort_by"
        assert mo.call_args[0][5] is None  # "order_by"
        assert mo.call_args[0][6] is None  # "status"

    @pytest.mark.parametrize(
        "offset_data, data2",
        [({"offset": 1}, 1), ({"offset": 0}, 0)],
    )
    def test_get_design_normal_case_specify_offset(self, setup, mocker, offset_data, data2):
        test_response = {"status": "COMPLETED", "data": "result"}
        test_design_engine = "sample_design_engine_01"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_all_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            query_params=offset_data,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "COMPLETED"
        assert resp_dict["result"]["data"] == "result"
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] is None  # "fields"
        assert mo.call_args[0][2] is None  # "limit"
        assert mo.call_args[0][3] == data2  # "offset"
        assert mo.call_args[0][4] is None  # "sort_by"
        assert mo.call_args[0][5] is None  # "order_by"
        assert mo.call_args[0][6] is None  # "status"

    @pytest.mark.parametrize(
        "sort_by_data, data2",
        [({"sort_by": "startedAt"}, "startedAt"), ({"sort_by": "endedAt"}, "endedAt")],
    )
    def test_get_design_normal_case_specify_sort_by(self, setup, mocker, sort_by_data, data2):
        test_response = {"status": "COMPLETED", "data": "result"}
        test_design_engine = "sample_design_engine_01"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_all_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            query_params=sort_by_data,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "COMPLETED"
        assert resp_dict["result"]["data"] == "result"
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] is None  # "fields"
        assert mo.call_args[0][2] is None  # "limit"
        assert mo.call_args[0][3] is None  # "offset"
        assert mo.call_args[0][4] == data2  # "sort_by"
        assert mo.call_args[0][5] is None  # "order_by"
        assert mo.call_args[0][6] is None  # "status"

    @pytest.mark.parametrize(
        "order_by_data, data2",
        [({"order_by": "desc"}, "desc"), ({"order_by": "asc"}, "asc")],
    )
    def test_get_design_normal_case_specify_order_by(self, setup, mocker, order_by_data, data2):
        test_response = {"status": "COMPLETED", "data": "result"}
        test_design_engine = "sample_design_engine_01"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_all_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            query_params=order_by_data,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "COMPLETED"
        assert resp_dict["result"]["data"] == "result"
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] is None  # "fields"
        assert mo.call_args[0][2] is None  # "limit"
        assert mo.call_args[0][3] is None  # "offset"
        assert mo.call_args[0][4] is None  # "sort_by"
        assert mo.call_args[0][5] == data2  # "order_by"
        assert mo.call_args[0][6] is None  # "status"

    @pytest.mark.parametrize(
        "status_data, data2",
        [
            ({"status": ["COMPLETED"]}, ["COMPLETED"]),
            ({"status": ["IN_PROGRESS"]}, ["IN_PROGRESS"]),
            ({"status": ["FAILED"]}, ["FAILED"]),
            ({"status": ["CANCELED"]}, ["CANCELED"]),
            ({"status": ["CANCELING"]}, ["CANCELING"]),
            ({"status": ["COMPLETED", "IN_PROGRESS"]}, ["COMPLETED", "IN_PROGRESS"]),
            ({"status": ["COMPLETED", "FAILED"]}, ["COMPLETED", "FAILED"]),
            ({"status": ["COMPLETED", "CANCELED"]}, ["COMPLETED", "CANCELED"]),
            ({"status": ["COMPLETED", "CANCELING"]}, ["COMPLETED", "CANCELING"]),
            ({"status": ["IN_PROGRESS", "FAILED"]}, ["IN_PROGRESS", "FAILED"]),
            ({"status": ["IN_PROGRESS", "CANCELED"]}, ["IN_PROGRESS", "CANCELED"]),
            ({"status": ["IN_PROGRESS", "CANCELING"]}, ["IN_PROGRESS", "CANCELING"]),
            ({"status": ["FAILED", "CANCELED"]}, ["FAILED", "CANCELED"]),
            ({"status": ["FAILED", "CANCELING"]}, ["FAILED", "CANCELING"]),
            ({"status": ["CANCELED", "CANCELING"]}, ["CANCELED", "CANCELING"]),
            (
                {"status": ["COMPLETED", "IN_PROGRESS", "FAILED"]},
                ["COMPLETED", "IN_PROGRESS", "FAILED"],
            ),
            (
                {"status": ["COMPLETED", "IN_PROGRESS", "CANCELED"]},
                ["COMPLETED", "IN_PROGRESS", "CANCELED"],
            ),
            (
                {"status": ["COMPLETED", "IN_PROGRESS", "CANCELING"]},
                ["COMPLETED", "IN_PROGRESS", "CANCELING"],
            ),
            (
                {"status": ["COMPLETED", "FAILED", "CANCELED"]},
                ["COMPLETED", "FAILED", "CANCELED"],
            ),
            (
                {"status": ["COMPLETED", "FAILED", "CANCELING"]},
                ["COMPLETED", "FAILED", "CANCELING"],
            ),
            (
                {"status": ["COMPLETED", "CANCELED", "CANCELING"]},
                ["COMPLETED", "CANCELED", "CANCELING"],
            ),
            (
                {"status": ["IN_PROGRESS", "FAILED", "CANCELED"]},
                ["IN_PROGRESS", "FAILED", "CANCELED"],
            ),
            (
                {"status": ["IN_PROGRESS", "FAILED", "CANCELING"]},
                ["IN_PROGRESS", "FAILED", "CANCELING"],
            ),
            (
                {"status": ["IN_PROGRESS", "CANCELED", "CANCELING"]},
                ["IN_PROGRESS", "CANCELED", "CANCELING"],
            ),
            (
                {"status": ["FAILED", "CANCELED", "CANCELING"]},
                ["FAILED", "CANCELED", "CANCELING"],
            ),
            (
                {"status": ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELED"]},
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELED"],
            ),
            (
                {"status": ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELING"]},
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELING"],
            ),
            (
                {"status": ["COMPLETED", "IN_PROGRESS", "CANCELED", "CANCELING"]},
                ["COMPLETED", "IN_PROGRESS", "CANCELED", "CANCELING"],
            ),
            (
                {"status": ["COMPLETED", "FAILED", "CANCELED", "CANCELING"]},
                ["COMPLETED", "FAILED", "CANCELED", "CANCELING"],
            ),
            (
                {"status": ["IN_PROGRESS", "FAILED", "CANCELED", "CANCELING"]},
                ["IN_PROGRESS", "FAILED", "CANCELED", "CANCELING"],
            ),
            (
                {
                    "status": [
                        "COMPLETED",
                        "IN_PROGRESS",
                        "FAILED",
                        "CANCELED",
                        "CANCELING",
                    ]
                },
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELED", "CANCELING"],
            ),
        ],
    )
    def test_get_design_normal_case_specify_status(self, setup, mocker, status_data, data2):
        test_response = {"status": "COMPLETED", "data": "result"}
        test_design_engine = "sample_design_engine_01"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "get_all_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            query_params=status_data,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "COMPLETED"
        assert resp_dict["result"]["data"] == "result"
        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] is None  # "fields"
        assert mo.call_args[0][2] is None  # "limit"
        assert mo.call_args[0][3] is None  # "offset"
        assert mo.call_args[0][4] is None  # "sort_by"
        assert mo.call_args[0][5] is None  # "order_by"
        assert mo.call_args[0][6] == data2  # "status"

    def test_get_design_error_case_400_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(
            Plugin,
            "get_design",
            side_effect=PluginProcessException("Error was returned from design engine. Bad request: bad request.", 400),
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 400
        assert resp_dict["error_code"] == "E20009"
        assert (
            "Error was returned from sample_design_engine_01. Error was returned from design engine. Bad request: bad request."
            == resp_dict["error_message"]
        )

    def test_get_design_error_case_404_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(
            Plugin,
            "get_design",
            side_effect=PluginProcessException(
                "Error was returned from design engine. Design ID not found: Design ID not found.", 404
            ),
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 404
        assert resp_dict["error_code"] == "E20009"
        assert (
            "Error was returned from sample_design_engine_01. "
            "Error was returned from design engine. Design ID not found: Design ID not found."
            == resp_dict["error_message"]
        )

    def test_get_design_error_case_500_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(Plugin, "get_design", side_effect=PluginProcessException("ConnectionError.", 500))
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert "Error was returned from sample_design_engine_01. ConnectionError." == resp_dict["error_message"]

    def test_get_design_error_case_other_Exception_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(Plugin, "get_design", side_effect=Exception("other error."))
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.get_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert "Error was returned from sample_design_engine_01." == resp_dict["error_message"]

    def test_request_design_normal_case_design_id(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        # Verify the value of engine_name
        assert mo.call_args[0][0] == "sample_design_engine_01"
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2", "3"]
        assert mo.call_args[0][1]["nodes"][0]["resources"][0]["device"]["deviceID"] == "string"
        assert mo.call_args[0][1]["resources"][0]["device"]["deviceID"] == "string"
        assert mo.call_args[0][1]["noCondition"] is False
        assert mo.call_args[0][1]["partialDesign"] is True
        assert mo.call_args[0][1]["designAllNodes"] is False
        assert mo.call_args[0][1]["serviceSetRequestResources"] == []
        assert mo.call_args[0][1]["colocateGroups"] == {}
        assert mo.call_args[0][1]["services"][0]["id"] == "1"
        assert mo.call_args[0][1]["requestID"] == "3jdsjalkduf1jfdoiaajlsadai"
        assert (
            mo.call_args[0][1]["policies"]["nodeConfigurationPolicy"]["hardwareConnectionsLimit"]["cpu"]["maxNum"] == 5
        )

    @pytest.mark.parametrize(
        "data1",
        [
            (
                [
                    RequestParams.OPTION_FLAGS,
                    RequestParams.SERVICE_SET_REQUEST_RESOURCES,
                    RequestParams.SERVICES,
                    RequestParams.POLICIES,
                ]
            ),
        ],
    )
    def test_request_design_normal_case_specified_request_params01(self, httpserver: HTTPServer, setup, mocker, data1):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_resource_group_id = []
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = data1
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert mo.call_args[0][0] == "sample_design_engine_01"
        assert "targetNodeIDs" not in mo.call_args[0][1]
        assert "nodes" not in mo.call_args[0][1]
        assert "resources" not in mo.call_args[0][1]
        assert "requestID" not in mo.call_args[0][1]
        assert mo.call_args[0][1]["noCondition"] is False
        assert mo.call_args[0][1]["partialDesign"] is True
        assert mo.call_args[0][1]["designAllNodes"] is False
        assert mo.call_args[0][1]["serviceSetRequestResources"] == []
        assert mo.call_args[0][1]["services"][0]["id"] == "1"
        assert mo.call_args[0][1]["colocateGroups"] == {}
        assert (
            mo.call_args[0][1]["policies"]["nodeConfigurationPolicy"]["hardwareConnectionsLimit"]["cpu"]["maxNum"] == 5
        )

    @pytest.mark.parametrize(
        "data1",
        [
            (
                [
                    RequestParams.TARGET_NODE_IDS,
                    RequestParams.NODES,
                    RequestParams.RESOURCES,
                    RequestParams.REQUEST_ID,
                ]
            ),
        ],
    )
    def test_request_design_normal_case_specified_request_params02(self, httpserver: HTTPServer, setup, mocker, data1):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_resource_group_id = []
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = data1
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert mo.call_args[0][0] == "sample_design_engine_01"
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2", "3"]
        assert mo.call_args[0][1]["nodes"][0]["resources"][0]["device"]["deviceID"] == "string"
        assert mo.call_args[0][1]["resources"][0]["device"]["deviceID"] == "string"
        assert "noCondition" not in mo.call_args[0][1]
        assert "partialDesign" not in mo.call_args[0][1]
        assert "designAllNodes" not in mo.call_args[0][1]
        assert "serviceSetRequestResources" not in mo.call_args[0][1]
        assert "colocateGroups" not in mo.call_args[0][1]
        assert "services" not in mo.call_args[0][1]
        assert "policies" not in mo.call_args[0][1]
        assert mo.call_args[0][1]["requestID"] == "3jdsjalkduf1jfdoiaajlsadai"

    def test_request_design_normal_case_partial_design_false(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = False
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        # Verify the value of engine_name
        assert mo.call_args[0][0] == "sample_design_engine_01"
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == []
        assert mo.call_args[0][1]["nodes"][0]["resources"][0]["device"]["deviceID"] == "string"
        assert mo.call_args[0][1]["resources"][0]["device"]["deviceID"] == "string"
        assert mo.call_args[0][1]["noCondition"] is False
        assert mo.call_args[0][1]["partialDesign"] is False
        assert mo.call_args[0][1]["designAllNodes"] is True
        assert mo.call_args[0][1]["serviceSetRequestResources"] == []
        assert mo.call_args[0][1]["colocateGroups"] == {}
        assert mo.call_args[0][1]["services"][1]["id"] == "2"
        assert mo.call_args[0][1]["requestID"] == "3jdsjalkduf1jfdoiaajlsadai"
        assert (
            mo.call_args[0][1]["policies"]["nodeConfigurationPolicy"]["hardwareConnectionsLimit"]["cpu"]["maxNum"] == 5
        )

    def test_request_design_normal_case_design_id_empty(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = ""
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == ""

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        # Verify the value of engine_name
        assert mo.call_args[0][0] == "sample_design_engine_01"
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2", "3"]
        assert mo.call_args[0][1]["nodes"][0]["resources"][0]["device"]["deviceID"] == "string"
        assert mo.call_args[0][1]["resources"][0]["device"]["deviceID"] == "string"
        assert mo.call_args[0][1]["noCondition"] is False
        assert mo.call_args[0][1]["partialDesign"] is True
        assert mo.call_args[0][1]["designAllNodes"] is False
        assert mo.call_args[0][1]["serviceSetRequestResources"] == []
        assert mo.call_args[0][1]["colocateGroups"] == {}
        assert mo.call_args[0][1]["services"][0]["id"] == "1"
        assert mo.call_args[0][1]["requestID"] == "3jdsjalkduf1jfdoiaajlsadai"
        assert (
            mo.call_args[0][1]["policies"]["nodeConfigurationPolicy"]["hardwareConnectionsLimit"]["cpu"]["maxNum"] == 5
        )

    def test_request_design_error_case_policy_manager_timeout(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        def sleeping(request):
            time.sleep(2)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_handler(sleeping)

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )

        # The number of times request_design was called
        assert mo.call_count == 0

        assert resp_dict["return_value"] == 6
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20006"
        assert resp_dict["error_message"] == "Internal server error."

    def test_request_design_error_case_policy_manager_json_400(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"code": "E10001","message": "Value is not valid integer"}',
                status=400,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0

        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 400
        assert resp_dict["error_code"] == "E20003"
        assert resp_dict["error_message"] == "Error was returned from Policy Manager. Value is not valid integer"

    def test_request_design_error_case_policy_manager_other_400(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"code": "E10001","message": "Value is not valid integer"}',
                status=400,
                content_type="text/html; charset=utf-8",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0

        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 400
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Policy Manager." in resp_dict["error_message"]

    def test_request_design_error_case_policy_manager_500(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"code": "E10002","message": "Failed to load policydb_config.yaml"}',
                status=500,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert (
            resp_dict["error_message"] == "Error was returned from Policy Manager. Failed to load policydb_config.yaml"
        )

    def test_request_design_error_case_policy_manager_response_empty(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_response(
            werkzeug.Response(
                response=b"{}",
                status=500,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Policy Manager." in resp_dict["error_message"]

    def test_request_design_error_case_policy_manager_unexpected_status_code(
        self, httpserver: HTTPServer, setup, mocker
    ):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_response(
            werkzeug.Response(
                response=b"{}",
                status=510,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Policy Manager." in resp_dict["error_message"]

    def test_request_design_error_case_policy_manager_connection_error(
        self, httpserver: HTTPServer, setup, mocker, connect_error_policy
    ):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 5
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20005"
        assert resp_dict["error_message"] == "Failed to connect to http://192.168.128.100:8001/cdim/api/v1/policies."

    def test_request_design_error_case_policy_manager_invalid_data(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        test_policy = {
            "count": 1,
            "policies": [
                {
                    "policyID": "d8eceb14da",
                    "title": "node configuration constraints",
                    "policy": {
                        "hardwareConnectionsLimit": {
                            "cpu": {"maxNum": 5, "minNum": 1},
                            "memory": {"maxNum": 5, "minNum": 1},
                        }
                    },
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                }
            ],
        }

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 6
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20006"
        assert (
            "Internal server error. Invalid response from Policy Manager. Not exist key: category."
            in resp_dict["error_message"]
        )

    def test_request_design_error_case_nodes_empty(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        # The returned information does not contain nodes
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "nodesXXX":[{"resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 6
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20006"
        assert (
            resp_dict["error_message"]
            == "Internal server error. Invalid response from Configuration Manager. Not exist key: nodes."
        )

    def test_request_design_error_case_nodes_timeout(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        def sleeping(request):
            time.sleep(2)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_handler(sleeping)

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 6
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20006"
        assert resp_dict["error_message"] == "Internal server error."

    def test_request_design_error_case_nodes_other_500(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"code": "E10001","message": "Value is not valid integer"}',
                status=500,
                content_type="text/html; charset=utf-8",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Configuration Manager." in resp_dict["error_message"]

    def test_request_design_error_case_nodes_500(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"code": "E10002","message": "Failed to XXXX"}',
                status=500,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert resp_dict["error_message"] == "Error was returned from Configuration Manager. Failed to XXXX"

    def test_request_design_error_case_nodes_response_empty(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b"{}",
                status=500,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Configuration Manager." in resp_dict["error_message"]

    def test_request_design_error_case_nodes_unexpected_status_code(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b"{}",
                status=510,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Configuration Manager." in resp_dict["error_message"]

    def test_request_design_resources_none_resources_key(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "nodes":[{"resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        # The returned information does not contain resources
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resourcesXXX":[{"devices":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 6
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20006"
        assert (
            resp_dict["error_message"]
            == "Internal server error. Invalid response from Configuration Manager. Not exist key: resources."
        )

    def test_request_design_resources_count_0(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "nodes":[{"resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        # The returned information contained 0 items
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 0, "resources":[]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 7
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20007"
        assert resp_dict["error_message"] == "Design cannot be completed because the resource is not found."

    def test_request_design_resources_none_count_key(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        # The returned information contained 0 items
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"countXXX": 0, "resources":[]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 6
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20006"
        assert (
            resp_dict["error_message"]
            == "Internal server error. Invalid response from Configuration Manager. Not exist key: count."
        )

    def test_request_design_error_case_resources_timeout(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        def sleeping(request):
            time.sleep(2)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_handler(sleeping)

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 6
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20006"
        assert resp_dict["error_message"] == "Internal server error."

    def test_request_design_error_case_resources_other_500(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"code": "E10001","message": "Value is not valid integer"}',
                status=500,
                content_type="text/html; charset=utf-8",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Configuration Manager." in resp_dict["error_message"]

    def test_request_design_error_case_resources_500(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"code": "E10002","message": "Failed to XXX"}',
                status=500,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert resp_dict["error_message"] == "Error was returned from Configuration Manager. Failed to XXX"

    def test_request_design_error_case_resources_response_empty(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b"{}",
                status=500,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Configuration Manager." in resp_dict["error_message"]

    def test_request_desig_error_case_resources_unexpected_status_code(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b"{}",
                status=510,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 3
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20003"
        assert "Error was returned from Configuration Manager." in resp_dict["error_message"]

    def test_request_design_error_case_nodes_Connection_error(
        self, httpserver: HTTPServer, setup, mocker, connect_error_configuration
    ):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"devices":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 0
        assert resp_dict["return_value"] == 5
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20005"
        assert resp_dict["error_message"] == "Failed to connect to http://192.168.128.100:8001/cdim/api/v1/nodes."

    def test_request_design_error_case_400_PluginProcessException(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(
            Plugin,
            "request_design",
            side_effect=PluginProcessException("Following request body are required design engine", 400),
        )
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"devices":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 1
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 400
        assert resp_dict["error_code"] == "E20009"
        assert (
            resp_dict["error_message"]
            == "Error was returned from sample_design_engine_01. Following request body are required design engine"
        )

    def test_request_design_error_case_500_PluginProcessException(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(
            Plugin,
            "request_design",
            side_effect=PluginProcessException("Error was returned from design engine.", 500),
        )
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"devices":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        # The number of times request_design was called
        assert mo.call_count == 1
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert (
            resp_dict["error_message"]
            == "Error was returned from sample_design_engine_01. Error was returned from design engine."
        )

    def test_request_design_error_case_other_Exception(self, httpserver: HTTPServer, connect_error_design, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(
            Plugin,
            "request_design",
            side_effect=Exception("Error."),
        )
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)

        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"devices":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )

        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert mo.call_count == 1
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert resp_dict["error_message"] == "Error was returned from sample_design_engine_01."

    def test_extract_service_node_services_none(self, setup):
        test_service_list = None
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)

        assert result == []

    def test_extract_service_node_multiple_services_and_not_instances(self, setup):
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2"},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)

        assert sorted(result) == ["1", "2"]

    def test_extract_service_node_not_instances(self, setup):
        test_service_list = [
            {"id": "1"},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)

        assert result == []

    def test_extract_service_node_multiple_services_and_instances_empty(self, setup):
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {
                "id": "2",
                "instances": [],
            },
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)
        assert sorted(result) == ["1", "2"]

    def test_extract_service_node_instances_empty(self, setup):
        test_service_list = [
            {"id": "1", "instances": []},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)
        assert result == []

    def test_extract_service_node_multiple_services_and_not_nodeID_in_instances(self, setup):
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeid": "1"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)
        assert sorted(result) == ["1", "2"]

    def test_extract_service_node_not_nodeID_in_instances(self, setup):
        test_service_list = [
            {"id": "1", "instances": [{"nodeid": "1"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)
        assert result == []

    def test_extract_service_node_multiple_services_and_duplicated_nodeID(self, setup):
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)
        assert sorted(result) == ["1", "2", "4"]

    def test_extract_service_node_not_duplicate_nodeID(self, setup):
        test_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "3"}, {"nodeID": "4"}]},
            {"id": "3", "instances": [{"nodeID": "5"}, {"nodeID": "6"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_service_list)
        assert sorted(result) == ["1", "2", "3", "4", "5", "6"]

    def test_extract_service_node_target_services_none(self, setup):
        test_target_service_list = None
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)

        assert result == []

    def test_extract_service_node_multiple_target_services_and_not_instances(self, setup):
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2"},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)

        assert sorted(result) == ["1", "2"]

    def test_extract_service_node_not_target_instances(self, setup):
        test_target_service_list = [
            {"id": "1"},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)

        assert result == []

    def test_extract_service_node_multiple_target_services_and_instances_empty(self, setup):
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {
                "id": "2",
                "instances": [],
            },
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)
        assert sorted(result) == ["1", "2"]

    def test_extract_service_node_target_instances_empty(self, setup):
        test_target_service_list = [
            {"id": "1", "instances": []},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)
        assert result == []

    def test_extract_service_node_multiple_target_services_and_not_nodeID_in_instances(self, setup):
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeid": "1"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)
        assert sorted(result) == ["1", "2"]

    def test_extract_service_node_not_target_nodeID_in_instances(self, setup):
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeid": "1"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)
        assert result == []

    def test_extract_service_node_multiple_services_and_duplicated_target_nodeID(self, setup):
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)
        assert sorted(result) == ["1", "2", "4"]

    def test_extract_service_node_not_duplicate_target_nodeID(self, setup):
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "2", "instances": [{"nodeID": "3"}, {"nodeID": "4"}]},
            {"id": "3", "instances": [{"nodeID": "5"}, {"nodeID": "6"}]},
        ]
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        result = test_layout_design_mgr._extract_service_node(test_target_service_list)
        assert sorted(result) == ["1", "2", "3", "4", "5", "6"]

    def test_extract_redesign_node_normal_case_diplicated_nodeID(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "3", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2", "3"]

    def test_extract_redesign_node_normal_case_not_diplicated_nodeID(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2", "3", "4"]

    def test_extract_redesign_node_when_node_not_specified_in_params(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "3", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2"]

    def test_extract_redesign_node_not_id_in_node_info(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "3", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"ID":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"ID":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"ID":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"ID":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2"]

    def test_extract_redesign_node_normal_case_services_empty(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = []
        test_target_service_list = [
            {"id": "1", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
        ]
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["1", "2", "3", "4"]

    def test_extract_redesign_node_normal_case_target_services_empty(self, httpserver: HTTPServer, setup, mocker):
        test_request_resource = []
        test_colocate_groups = {}
        test_service_list = [
            {"id": "2", "instances": [{"nodeID": "1"}, {"nodeID": "2"}]},
            {"id": "3", "instances": [{"nodeID": "1"}, {"nodeID": "4"}]},
        ]
        test_target_service_list = []
        test_request_id = "3jdsjalkduf1jfdoiaajlsadai"
        test_partial_design = True
        test_no_condition = False
        test_design_engine = "sample_design_engine_01"
        test_resource_group_id = []
        test_response = "636ddde1ba39547845db0628"
        request_params_sample = [
            RequestParams.TARGET_NODE_IDS,
            RequestParams.NODES,
            RequestParams.RESOURCES,
            RequestParams.REQUEST_ID,
            RequestParams.OPTION_FLAGS,
            RequestParams.SERVICE_SET_REQUEST_RESOURCES,
            RequestParams.SERVICES,
            RequestParams.POLICIES,
        ]
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "request_design", return_value=test_response)
        mocker.patch.object(Plugin, "get_request_params", return_value=request_params_sample)
        httpserver.expect_request("/cdim/api/v1/policies", method="GET").respond_with_json(test_policy)
        httpserver.expect_request("/cdim/api/v1/nodes", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 4, "nodes":[{"id":"1","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"2","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"3","resources":[{"device":{"deviceID": "string"}}]},'
                b'{"id":"4","resources":[{"device":{"deviceID": "string"}}]}]}',
                status=200,
                content_type="application/json",
            )
        )
        httpserver.expect_request("/cdim/api/v1/resources", method="GET").respond_with_response(
            werkzeug.Response(
                response=b'{"count": 1, "resources":[{"device":{"deviceID": "string"}}]}',
                status=200,
                content_type="application/json",
            )
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.request_design(
            test_plugin,
            test_request_resource,
            test_colocate_groups,
            test_service_list,
            test_target_service_list,
            test_request_id,
            test_design_engine,
            test_resource_group_id,
            test_no_condition,
            test_partial_design,
        )
        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["designID"] == "636ddde1ba39547845db0628"

        # The number of times request_design was called
        assert mo.call_count == 1
        # Verify the arguments passed to request_design
        assert sorted(mo.call_args[0][1]["targetNodeIDs"]) == ["3"]

    def test_create_policies_from_result_policies_transformation(self, setup):
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        return_constraint = test_layout_design_mgr._create_policies_from_result(test_policy)
        print(return_constraint)
        assert return_constraint == {
            "nodeConfigurationPolicy": {"hardwareConnectionsLimit": {"cpu": {"maxNum": 5, "minNum": 1}}},
            "systemOperationPolicy": {"useThreshold": {"cpu": {"value": 80, "unit": "percent", "comparison": "lt"}}},
        }

    def test_create_policies_from_result_policies_in_policy_transformation(self, setup):
        test_policy_2 = {
            "count": 1,
            "policies": [
                {
                    "policyID": "d8eceb14da",
                    "category": "nodeConfigurationPolicy",
                    "title": "node configuration constraints",
                    "policy": {
                        "hardwareConnectionsLimit": {
                            "cpu": {"maxNum": 5, "minNum": 1},
                            "memory": {"maxNum": 5, "minNum": 1},
                        }
                    },
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                }
            ],
        }
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        return_constraint = test_layout_design_mgr._create_policies_from_result(test_policy_2)
        print(return_constraint)
        assert return_constraint == {
            "nodeConfigurationPolicy": {
                "hardwareConnectionsLimit": {
                    "cpu": {"maxNum": 5, "minNum": 1},
                    "memory": {"maxNum": 5, "minNum": 1},
                },
            }
        }

    def test__create_policies_from_result_policies_in_policy_transformation(self, setup):
        test_policy_3 = {
            "count": 2,
            "policies": [
                {
                    "policyID": "d8eceb14da",
                    "category": "nodeConfigurationPolicy",
                    "title": "node configuration constraints",
                    "policy": {
                        "hardwareConnectionsLimit": {
                            "cpu": {"maxNum": 5, "minNum": 1},
                        }
                    },
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                },
                {
                    "policyID": "d8eceb14da",
                    "category": "nodeConfigurationPolicy",
                    "title": "node configuration constraints",
                    "policy": {
                        "hardwareConnectionsLimit": {
                            "memory": {"maxNum": 5, "minNum": 1},
                        }
                    },
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                },
            ],
        }
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        return_constraint = test_layout_design_mgr._create_policies_from_result(test_policy_3)
        print(return_constraint)
        assert return_constraint == {
            "nodeConfigurationPolicy": {
                "hardwareConnectionsLimit": {
                    "cpu": {"maxNum": 5, "minNum": 1},
                    "memory": {"maxNum": 5, "minNum": 1},
                },
            }
        }

    def test_create_policies_from_result__policies_in_policy_and_policies_transformation(self, setup):
        test_policy_4 = {
            "count": 2,
            "policies": [
                {
                    "policyID": "d8eceb14da",
                    "category": "nodeConfigurationPolicy",
                    "title": "node configuration constraints",
                    "policy": {
                        "hardwareConnectionsLimit": {
                            "cpu": {"maxNum": 5, "minNum": 1},
                            "memory": {"maxNum": 5, "minNum": 1},
                        }
                    },
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                },
                {
                    "policyID": "d8eceb14da",
                    "category": "nodeConfigurationPolicy",
                    "title": "node configuration constraints",
                    "policy": {
                        "hardwareConnectionsLimit": {
                            "storage": {"maxNum": 5, "minNum": 1},
                            "networkInterface": {"maxNum": 5, "minNum": 1},
                        }
                    },
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                },
            ],
        }
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        return_constraint = test_layout_design_mgr._create_policies_from_result(test_policy_4)
        print(return_constraint)
        assert return_constraint == {
            "nodeConfigurationPolicy": {
                "hardwareConnectionsLimit": {
                    "cpu": {"maxNum": 5, "minNum": 1},
                    "memory": {"maxNum": 5, "minNum": 1},
                    "storage": {"maxNum": 5, "minNum": 1},
                    "networkInterface": {"maxNum": 5, "minNum": 1},
                },
            }
        }

    def test_create_policies_from_result_not_set_required_parameters(self, setup):
        test_policy_5 = {"count": 0}
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        try:
            test_layout_design_mgr._create_policies_from_result(test_policy_5)
        except Exception as err:  # pylint: disable=W0703
            assert str(err) == "Invalid response from Policy Manager. Not exist key: policies."
        else:
            assert False

    def test_create_policies_from_result_not_included_category_name_in_policies(self, setup):
        test_policy_7 = {
            "count": 1,
            "policies": [
                {
                    "policyID": "d8eceb14da",
                    "title": "node configuration constraints",
                    "policy": {
                        "hardwareConnectionsLimit": {
                            "cpu": {"maxNum": 5, "minNum": 1},
                            "memory": {"maxNum": 5, "minNum": 1},
                        }
                    },
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                }
            ],
        }
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        try:
            test_layout_design_mgr._create_policies_from_result(test_policy_7)
        except Exception as err:  # pylint: disable=W0703
            assert str(err) == "Invalid response from Policy Manager. Not exist key: category."
        else:
            assert False

    def test_create_policies_from_result_not_included_policy_in_policies(self, setup):
        test_policy_8 = {
            "count": 1,
            "policies": [
                {
                    "policyID": "d8eceb14da",
                    "title": "node configuration constraints",
                    "category": "nodeConfigurationPolicy",
                    "enabled": True,
                    "registereddate": "2023-05-10 00:00:00",
                    "updateddate": "2023-05-10 00:00:00",
                }
            ],
        }
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        try:
            test_layout_design_mgr._create_policies_from_result(test_policy_8)
        except Exception as err:  # pylint: disable=W0703
            assert str(err) == "Invalid response from Policy Manager. Not exist key: policy."
        else:
            assert False

    def test_put_design_normal_case_200(self, setup, mocker):
        test_response = "CANCELED"
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "cancel_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.put_design(
            plugin=test_plugin, design_engine=test_design_engine, design_id=test_design_id
        )

        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 200
        assert resp_dict["result"]["status"] == "CANCELED"
        assert resp_dict["status"] == "CANCELED"

        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] == test_design_id

    def test_put_design_normal_case_202(self, setup, mocker):
        test_response = "CANCELING"
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "cancel_design", return_value=test_response)
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.put_design(
            plugin=test_plugin, design_engine=test_design_engine, design_id=test_design_id
        )

        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 202
        assert resp_dict["result"]["status"] == "CANCELING"
        assert resp_dict["status"] == "CANCELING"

        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] == test_design_id

    def test_put_design_error_case_400_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(
            Plugin,
            "cancel_design",
            side_effect=PluginProcessException(
                "Invalid value is specified for query parameters. query name: action", 400
            ),
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.put_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 400
        assert resp_dict["error_code"] == "E20009"
        assert (
            "Error was returned from sample_design_engine_01. Invalid value is specified for query parameters. query name: action"
            == resp_dict["error_message"]
        )

    def test_put_design_error_case_404_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(
            Plugin,
            "cancel_design",
            side_effect=PluginProcessException(
                "Error was returned from design engine. Design ID Not Found: Design ID not found", 404
            ),
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.put_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 404
        assert resp_dict["error_code"] == "E20009"
        assert (
            "Error was returned from sample_design_engine_01. "
            "Error was returned from design engine. "
            "Design ID Not Found: Design ID not found" == resp_dict["error_message"]
        )

    def test_put_design_error_case_409_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(
            Plugin,
            "cancel_design",
            side_effect=PluginProcessException(
                "Error was returned from design engine. Could Not Change Status: Current status is completed", 409
            ),
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.put_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 409
        assert resp_dict["error_code"] == "E20009"
        assert (
            "Error was returned from sample_design_engine_01. "
            "Error was returned from design engine. "
            "Could Not Change Status: Current status is completed" == resp_dict["error_message"]
        )

    def test_put_design_error_case_500_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(Plugin, "cancel_design", side_effect=PluginProcessException("ConnectionError.", 500))
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.put_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert "Error was returned from sample_design_engine_01. ConnectionError." == resp_dict["error_message"]

    def test_put_design_error_case_other_Exception_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(Plugin, "cancel_design", side_effect=Exception("other error."))
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.put_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert "Error was returned from sample_design_engine_01." == resp_dict["error_message"]

    def test_delete_design_normal_case(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mo = mocker.patch.object(Plugin, "delete_design")
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.delete_design(
            plugin=test_plugin, design_engine=test_design_engine, design_id=test_design_id
        )

        assert resp_dict["return_value"] == 0
        assert resp_dict["status_code"] == 204

        # Verification of arguments in mock
        assert mo.call_args[0][0] == test_design_engine
        assert mo.call_args[0][1] == test_design_id

    def test_delete_design_error_case_404_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(
            Plugin,
            "delete_design",
            side_effect=PluginProcessException(
                "Error was returned from design engine. Design ID Not Found: Design ID not found", 404
            ),
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.delete_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 404
        assert resp_dict["error_code"] == "E20009"
        assert (
            "Error was returned from sample_design_engine_01. "
            "Error was returned from design engine. "
            "Design ID Not Found: Design ID not found" == resp_dict["error_message"]
        )

    def test_delete_design_error_case_500_PluginProcessException_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(
            Plugin,
            "delete_design",
            side_effect=PluginProcessException("Failed to connect to http://localhost:8001/designs.", 500),
        )
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.delete_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert (
            "Error was returned from sample_design_engine_01. Failed to connect to http://localhost:8001/designs."
            == resp_dict["error_message"]
        )

    def test_delete_design_error_case_other_Exception_error(self, setup, mocker):
        test_design_engine = "sample_design_engine_01"
        test_design_id = "123"
        test_plugin = Plugin(BaseDesignEnginePlugin)
        mocker.patch.object(Plugin, "delete_design", side_effect=Exception("other error."))
        test_layout_design_mgr = LayoutDesignMgr(configs=self.test_configs, logger=self.test_logger)
        resp_dict = test_layout_design_mgr.delete_design(
            plugin=test_plugin,
            design_engine=test_design_engine,
            design_id=test_design_id,
        )
        assert resp_dict["return_value"] == 9
        assert resp_dict["status_code"] == 500
        assert resp_dict["error_code"] == "E20009"
        assert "Error was returned from sample_design_engine_01." == resp_dict["error_message"]
