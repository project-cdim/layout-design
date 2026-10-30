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
import shutil
from copy import deepcopy
from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.exceptions import PluginProcessException
from common.logger import Logger
from common.plugin import Plugin
from layoutdesign_server import layoutdesign_server
from layoutdesign_server.layoutdesign_server import app
from tests import common_test

CONFIG_FILE = "src/config/layoutdesign_config.yaml"
LOG_CONFIG_FILE = "src/config/layoutdesign_log_config.yaml"

client = TestClient(app)

services_sample = [
    {
        "id": "string",
        "name": "string",
        "description": "<description>",
        "owner": "string",
        "instances": [
            {
                "id": "string",
                "requestInstanceID": "string",
                "status": "RUNNING",
                "nodeID": "string",
            }
        ],
    }
]

target_services_sample = [
    {
        "id": "string",
        "name": "string",
        "description": "<description>",
        "owner": "string",
        "instances": [
            {
                "id": "string",
                "requestInstanceID": "string",
                "status": "RUNNING",
                "nodeID": "string",
            }
        ],
    }
]

serviceSetRequestResources_sample = [
    {
        "id": "string",
        "serviceSetID": "string",
        "serviceSetName": "string",
        "serviceRequestResources": [
            {
                "id": "string",
                "serviceID": "string",
                "serviceName": "string",
                "colocateDenyGroupIDs": ["string"],
                "colocateRequireInstancesGroupIDs": ["string"],
                "shareServiceSet": True,
                "shareService": True,
                "colocateAllowInstancesGroupIDs": ["string"],
                "resource": {
                    "operatingSystem": "string",
                    "instances": [
                        {
                            "id": "string",
                            "requestInstanceID": "string",
                            "redundant": True,
                            "changed": True,
                            "cpu": {
                                "architecture": "string",
                                "coreNumber": 0,
                                "operatingSpeedMHz": 0,
                            },
                            "memory": {"size": 0, "operatingSpeedMHz": 0},
                            "storage": {"size": 0, "capableSpeedGbs": 0},
                            "gpu": [
                                {
                                    "architecture": "string",
                                    "coreNumber": 0,
                                    "operatingSpeedMHz": 0,
                                    "memorySize": 0,
                                    "deviceCount": 1,
                                },
                            ],
                            "fpga": {"architecture": "string"},
                            "networkInterface": {"bitRate": 0},
                            "graphicController": {"architecture": "string"},
                            "virtualMedia": {"architecture": "string"},
                            "accelerator": {"architecture": "string"},
                            "dsp": {"architecture": "string"},
                        },
                    ],
                },
            },
        ],
    },
]

colocateGroups_sample = {
    "denyGroups": [{"id": "string", "name": "string", "serviceIDs": ["string"]}],
    "requireGroups": [
        {
            "instancesGroupID": "string",
            "id": "string",
            "name": "string",
            "requires": [{"instances": [{"serviceID": "string", "requestInstanceID": "string"}]}],
        }
    ],
    "allowGroups": [
        {
            "instancesGroupID": "string",
            "id": "string",
            "name": "string",
            "allows": [{"instances": [{"serviceID": "string", "requestInstanceID": "string"}]}],
        }
    ],
}


class TestLayoutDesignServer:
    def test_fastapi_url_error_case_404_error(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine_01"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs/",
        )

        assert response.status_code == 404

    def test_get_design_engines_normal_case(self, config_file_backup, mocker):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(
            Plugin,
            "get_design_engines_info",
            return_value={
                "count": 1,
                "defaultDesignEngine": "sample_design_engine",
                "designEngines": [
                    {
                        "name": "sample_design_engine",
                        "description": "Sample Design Engine plugin",
                    }
                ],
            },
        )
        layoutdesign_server.main()

        response = client.get("/cdim/api/v1/layout-designs/design-engines")

        assert response.status_code == 200
        assert (
            response.content
            == b'{"count":1,"defaultDesignEngine":"sample_design_engine","designEngines":[{"name":"sample_design_engine","description":"Sample Design Engine plugin"}]}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_get_design_normal_case(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs/1234abcd",
        )

        assert response.status_code == 200
        assert response.content == b'{"data":"BBB","data2":"CCC","designID":"1234abcd"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args[0][2] == "1234abcd"

    def test_get_design_error_case_returned_error(self, config_file_backup, mocker):
        # in case return_value is other than 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 3,
            "status_code": 500,
            "error_code": "E20003",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs/1234abcd",
        )

        assert response.status_code == 500
        assert response.content == b'{"code":"E20003","message":"error_message_data"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_get_design_normal_case_specified_design_engine(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        test_design_engine = "designEngine=engine_1"
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["engine_1"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs/1234abcd?" + test_design_engine,
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"data":"BBB","data2":"CCC","designID":"1234abcd"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "engine_1"
        # check value of "design_id"
        mo.call_args[0][2] == "1234abcd"

    def test_get_design_error_case_not_exists_design_engine(self, config_file_backup, mocker):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        test_design_engine = "designEngine=sample_design_engine_01"
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs/1234abcd?" + test_design_engine,
        )

        # return below from FastAPI
        assert response.status_code == 400
        assert response.content == b'{"code":"E20001","message":"The specified design engine does not exist."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_get_all_design_normal_case(self, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs",
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{}}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # design_engine value check
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] is None
        assert mo.call_args.kwargs["query_params"]["limit"] == 100
        assert mo.call_args.kwargs["query_params"]["offset"] == 0
        assert mo.call_args.kwargs["query_params"]["sort_by"] == "startedAt"
        assert mo.call_args.kwargs["query_params"]["order_by"] == "desc"
        assert mo.call_args.kwargs["query_params"]["status"] is None

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ("fields=design", ["design"]),
            ("fields=conditions", ["conditions"]),
            ("fields=procedures", ["procedures"]),
            ("fields=design&fields=conditions", ["design", "conditions"]),
            ("fields=design&fields=procedures", ["design", "procedures"]),
            ("fields=conditions&fields=procedures", ["conditions", "procedures"]),
            (
                "fields=design&fields=conditions&fields=procedures",
                ["design", "conditions", "procedures"],
            ),
        ],
    )
    def test_get_all_design_normal_case_specified_fields(self, data1, data2, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{},"data":"BBB","data2":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] == data2
        assert mo.call_args.kwargs["query_params"]["limit"] == 100
        assert mo.call_args.kwargs["query_params"]["offset"] == 0
        assert mo.call_args.kwargs["query_params"]["sort_by"] == "startedAt"
        assert mo.call_args.kwargs["query_params"]["order_by"] == "desc"
        assert mo.call_args.kwargs["query_params"]["status"] is None

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ("limit=1", 1),
            ("limit=100", 100),
        ],
    )
    def test_get_all_design_normal_case_specified_limit(self, data1, data2, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{},"data":"BBB","data2":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] is None
        assert mo.call_args.kwargs["query_params"]["limit"] == data2
        assert mo.call_args.kwargs["query_params"]["offset"] == 0
        assert mo.call_args.kwargs["query_params"]["sort_by"] == "startedAt"
        assert mo.call_args.kwargs["query_params"]["order_by"] == "desc"
        assert mo.call_args.kwargs["query_params"]["status"] is None

    @pytest.mark.parametrize(
        "data1, data2",
        [("offset=0", 0), ("offset=1", 1)],
    )
    def test_get_all_design_normal_case_specified_offset(self, data1, data2, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        # retuurn below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{},"data":"BBB","data2":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] is None
        assert mo.call_args.kwargs["query_params"]["limit"] == 100
        assert mo.call_args.kwargs["query_params"]["offset"] == data2
        assert mo.call_args.kwargs["query_params"]["sort_by"] == "startedAt"
        assert mo.call_args.kwargs["query_params"]["order_by"] == "desc"
        assert mo.call_args.kwargs["query_params"]["status"] is None

    @pytest.mark.parametrize(
        "data1, data2",
        [("sortBy=startedAt", "startedAt"), ("sortBy=endedAt", "endedAt")],
    )
    def test_get_all_design_normal_case_specified_sort_by(self, data1, data2, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{},"data":"BBB","data2":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] is None
        assert mo.call_args.kwargs["query_params"]["limit"] == 100
        assert mo.call_args.kwargs["query_params"]["offset"] == 0
        assert mo.call_args.kwargs["query_params"]["sort_by"] == data2
        assert mo.call_args.kwargs["query_params"]["order_by"] == "desc"
        assert mo.call_args.kwargs["query_params"]["status"] is None

    @pytest.mark.parametrize(
        "data1, data2",
        [("orderBy=asc", "asc"), ("orderBy=desc", "desc")],
    )
    def test_get_all_design_normal_case_specified_order_by(self, data1, data2, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{},"data":"BBB","data2":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] is None
        assert mo.call_args.kwargs["query_params"]["limit"] == 100
        assert mo.call_args.kwargs["query_params"]["offset"] == 0
        assert mo.call_args.kwargs["query_params"]["sort_by"] == "startedAt"
        assert mo.call_args.kwargs["query_params"]["order_by"] == data2
        assert mo.call_args.kwargs["query_params"]["status"] is None

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ("status=COMPLETED", ["COMPLETED"]),
            ("status=IN_PROGRESS", ["IN_PROGRESS"]),
            ("status=FAILED", ["FAILED"]),
            ("status=CANCELED", ["CANCELED"]),
            ("status=CANCELING", ["CANCELING"]),
            ("status=COMPLETED&status=IN_PROGRESS", ["COMPLETED", "IN_PROGRESS"]),
            ("status=COMPLETED&status=FAILED", ["COMPLETED", "FAILED"]),
            ("status=COMPLETED&status=CANCELED", ["COMPLETED", "CANCELED"]),
            ("status=COMPLETED&status=CANCELING", ["COMPLETED", "CANCELING"]),
            ("status=IN_PROGRESS&status=FAILED", ["IN_PROGRESS", "FAILED"]),
            ("status=IN_PROGRESS&status=CANCELED", ["IN_PROGRESS", "CANCELED"]),
            ("status=IN_PROGRESS&status=CANCELING", ["IN_PROGRESS", "CANCELING"]),
            ("status=FAILED&status=CANCELED", ["FAILED", "CANCELED"]),
            ("status=FAILED&status=CANCELING", ["FAILED", "CANCELING"]),
            ("status=CANCELED&status=CANCELING", ["CANCELED", "CANCELING"]),
            (
                "status=COMPLETED&status=IN_PROGRESS&status=FAILED",
                ["COMPLETED", "IN_PROGRESS", "FAILED"],
            ),
            (
                "status=COMPLETED&status=IN_PROGRESS&status=CANCELED",
                ["COMPLETED", "IN_PROGRESS", "CANCELED"],
            ),
            (
                "status=COMPLETED&status=IN_PROGRESS&status=CANCELING",
                ["COMPLETED", "IN_PROGRESS", "CANCELING"],
            ),
            (
                "status=COMPLETED&status=FAILED&status=CANCELED",
                ["COMPLETED", "FAILED", "CANCELED"],
            ),
            (
                "status=COMPLETED&status=FAILED&status=CANCELING",
                ["COMPLETED", "FAILED", "CANCELING"],
            ),
            (
                "status=COMPLETED&status=CANCELED&status=CANCELING",
                ["COMPLETED", "CANCELED", "CANCELING"],
            ),
            (
                "status=IN_PROGRESS&status=FAILED&status=CANCELED",
                ["IN_PROGRESS", "FAILED", "CANCELED"],
            ),
            (
                "status=IN_PROGRESS&status=FAILED&status=CANCELING",
                ["IN_PROGRESS", "FAILED", "CANCELING"],
            ),
            (
                "status=IN_PROGRESS&status=CANCELED&status=CANCELING",
                ["IN_PROGRESS", "CANCELED", "CANCELING"],
            ),
            (
                "status=FAILED&status=CANCELED&status=CANCELING",
                ["FAILED", "CANCELED", "CANCELING"],
            ),
            (
                "status=COMPLETED&status=IN_PROGRESS&status=FAILED&status=CANCELED",
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELED"],
            ),
            (
                "status=COMPLETED&status=IN_PROGRESS&status=FAILED&status=CANCELING",
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELING"],
            ),
            (
                "status=COMPLETED&status=IN_PROGRESS&status=CANCELED&status=CANCELING",
                ["COMPLETED", "IN_PROGRESS", "CANCELED", "CANCELING"],
            ),
            (
                "status=COMPLETED&status=FAILED&status=CANCELED&status=CANCELING",
                ["COMPLETED", "FAILED", "CANCELED", "CANCELING"],
            ),
            (
                "status=IN_PROGRESS&status=FAILED&status=CANCELED&status=CANCELING",
                ["IN_PROGRESS", "FAILED", "CANCELED", "CANCELING"],
            ),
            (
                "status=COMPLETED&status=IN_PROGRESS&status=FAILED&status=CANCELED&status=CANCELING",
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELED", "CANCELING"],
            ),
        ],
    )
    def test_get_all_design_normal_case_specified_status(self, data1, data2, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{},"data":"BBB","data2":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "sample_design_engine"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] is None
        assert mo.call_args.kwargs["query_params"]["limit"] == 100
        assert mo.call_args.kwargs["query_params"]["offset"] == 0
        assert mo.call_args.kwargs["query_params"]["sort_by"] == "startedAt"
        assert mo.call_args.kwargs["query_params"]["order_by"] == "desc"
        assert mo.call_args.kwargs["query_params"]["status"] == data2

    def test_get_all_design_error_case_returned_error(self, config_file_backup, mocker):
        # in case return_value is other than 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 3,
            "status_code": 500,
            "error_code": "E20003",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs",
        )

        assert response.status_code == 500
        assert response.content == b'{"code":"E20003","message":"error_message_data"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    @pytest.mark.parametrize(
        "data1",
        [
            ("fields="),
            ("fields=aaaa"),
            ("fields=design&fields=bbbb"),
            ("fields=design&fields=design"),
            ("fields=design&fields=conditions&fields=procedures&fields=cccc"),
        ],
    )
    def test_get_all_design_error_case_specified_fields(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for query parameters. query name: fields"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [
            ("limit=0"),
            ("limit=-1"),
        ],
    )
    def test_get_all_design_error_case_specified_limit(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for query parameters. query name: limit"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [("limit="), ("limit=aaa"), ("limit=0.01")],
    )
    def test_get_all_design_error_case_specified_limit_float_value(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert b'"code":"E20001"' in response.content
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times get_design() is called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        ["offset=-1"],
    )
    def test_get_all_design_error_case_specified_offset(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for query parameters. query name: offset"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [("offset="), ("offset=aaa"), ("offset=0.01")],
    )
    def test_get_all_design_error_case_specified_offset_float_value(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert b'"code":"E20001"' in response.content
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times get_design() is called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [("sortBy="), ("sortBy=aaa"), ("sortBy=1")],
    )
    def test_get_all_design_error_case_specified_sort_by(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for query parameters. query name: sortBy"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [("orderBy="), ("orderBy=aaa"), ("orderBy=1")],
    )
    def test_get_all_design_error_case_specified_order_by(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for query parameters. query name: orderBy"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [
            ("status="),
            ("status=aaaa"),
            ("status=COMPLETED&status=COMPLETED"),
            ("status=COMPLETED&status=aaa"),
            ("status=COMPLETED&status=IN_PROGRESS&status=aaa"),
            ("status=COMPLETED&status=IN_PROGRESS&status=FAILED&status=aaa"),
            ("status=COMPLETED&status=IN_PROGRESS&status=FAILED&status=CANCELING&status=aaa"),
            ("status=COMPLETED&status=IN_PROGRESS&status=FAILED&status=CANCELING&status=CANCELED&status=aaa"),
        ],
    )
    def test_get_all_design_error_case_specified_status(self, data1, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + data1,
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for query parameters. query name: status"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of times get_design() is called
        assert mo.call_count == 0

    def test_get_all_design_normal_case_specified_design_engine(self, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        test_design_engine = "designEngine=engine_1"
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["engine_1"])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + test_design_engine,
        )

        # return below from FastAPI
        assert response.status_code == 200
        assert response.content == b'{"count":1,"designs":{},"data":"BBB","data2":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        # check number of time get_design() is called
        assert mo.call_count == 1
        # check args to get_design()
        # check value of "design_engine"
        assert mo.call_args[0][1] == "engine_1"
        # check value of "design_id"
        assert mo.call_args.kwargs["design_id"] is None
        # check values of query_params
        assert mo.call_args.kwargs["query_params"]["fields"] is None
        assert mo.call_args.kwargs["query_params"]["limit"] == 100
        assert mo.call_args.kwargs["query_params"]["offset"] == 0
        assert mo.call_args.kwargs["query_params"]["sort_by"] == "startedAt"
        assert mo.call_args.kwargs["query_params"]["order_by"] == "desc"
        assert mo.call_args.kwargs["query_params"]["status"] is None

    def test_get_all_design_error_case_not_exists_design_engine(self, config_file_backup, mocker):
        # return all design results when designID is not specified by get
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "designs": {}, "data": "BBB", "data2": "CCC"},
        }
        test_design_engine = "designEngine=sample_design_engine_01"

        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])
        layoutdesign_server.main()
        response = client.get(
            "/cdim/api/v1/layout-designs?" + test_design_engine,
        )

        # return below from FastAPI
        assert response.status_code == 400
        assert response.content == b'{"code":"E20001","message":"The specified design engine does not exist."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case(self, config_file_backup, mocker):
        # in case return_value is 0. (plugin: default)
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": ["123"],
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # check value of "resourceGroupIDs"
        assert mo.call_args[0][7] == ["123"]
        # check value of "noCondition"
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_post_design_normal_case_specified_design_engine(self, config_file_backup, mocker):
        # in case return_value is 0. (plugin: sample_engine)
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs?designEngine=sample_engine", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_post_design_error_case_not_exists_design_engine(self, config_file_backup, mocker):
        # in case return_value is 0. (plugin: sample_design_engine_01 which does not exist)
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs?designEngine=sample_design_engine_01", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 0

        assert response.status_code == 400
        assert response.content == b'{"code":"E20001","message":"The specified design engine does not exist."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_error_case_returned_error(self, config_file_backup, mocker):
        # in case return_value is other than 0. Returned error is returned from plugin.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 3,
            "status_code": 500,
            "error_code": "E20003",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": [],
            "colocateGroups": {},
            "services": [],
            "targetServices": [],
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 1

        assert response.status_code == 500
        assert response.content == b'{"code":"E20003","message":"error_message_data"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ([], []),
            (["123"], ["123"]),
            (["123", "456"], ["123", "456"]),
        ],
    )
    def test_post_design_normal_case_specified_resource_group_id(self, data1, data2, config_file_backup, mocker):
        # in case return_value is 0. Check specified resource group IDs.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": data1,
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "targetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] == data2
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

        # check response.status_code is 202
        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_not_specified_resource_group_id(self, config_file_backup, mocker):
        # no "resourceGroupIDs" parameter in request body
        # 202 (success) is returned because it is not a required parameter
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()

        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
        }

        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check value of "resourceGroupIDs"
        assert mo.call_args[0][7] is None

        # check response.status_code is 202
        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    @pytest.mark.parametrize(
        "data1",
        [
            ([123]),
            ([True]),
            ([123, "aaa"]),
            (["123", "123"]),
            (["123", "456", "456"]),
        ],
    )
    def test_post_design_error_case_invalid_resource_group_id(self, data1, config_file_backup, mocker):
        # in case return_value is other than 0. Invalid resource group IDs.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": data1,
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
        }

        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 0

        assert response.status_code == HTTPStatus.BAD_REQUEST.value
        assert response.content == b'{"code":"E20001","message":"Invalid value is specified for resourceGroupIDs."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_not_exists_requestID(self, config_file_backup, mocker):
        # no "requestID" parameter (not required) in request body
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": [],
            "serviceSetRequestResources": [],
            "colocateGroups": {},
            "services": [],
            "targetServices": [],
        }

        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 1

        # check response.status_code is 202
        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_not_exists_services(self, config_file_backup, mocker):
        # no "services" parameter (not required) in request body
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": [],
            "requestID": "AAAAA",
            "serviceSetRequestResources": [],
            "colocateGroups": {},
            "targetServices": [],
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 1

        # check response.status_code is 202
        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_error_case_invalid_services(self, config_file_backup, mocker):
        # in case return_value is 0. Invalid "services" parameter in request body.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        # set value of "name" to inproper value
        services_sample_local_0 = services_sample[0].copy()
        services_sample_local = [services_sample_local_0]
        del services_sample_local[0]["name"]
        services_sample_local[0]["name"] = True

        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": [],
            "colocateGroups": {},
            "services": services_sample_local,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 0

        assert response.status_code == HTTPStatus.BAD_REQUEST.value
        assert response.content == b'{"code":"E20001","message":"Invalid value is specified for services."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_not_exists_targetServices(self, config_file_backup, mocker):
        # no "services" parameter (not required) in request body
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": [],
            "requestID": "AAAAA",
            "serviceSetRequestResources": [],
            "colocateGroups": {},
            "services": [],
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 1

        # check response.status_code is 202
        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_error_case_invalid_targetServices(self, config_file_backup, mocker):
        # in case return_value is 0. Invalid "targetServices" parameter in request body.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        # set value of "name" to inproper value
        services_sample_local_0 = services_sample[0].copy()
        services_sample_local = [services_sample_local_0]
        del services_sample_local[0]["name"]
        services_sample_local[0]["name"] = True

        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": [],
            "colocateGroups": {},
            "services": [],
            "targetServices": services_sample_local,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 0

        assert response.status_code == HTTPStatus.BAD_REQUEST.value
        assert response.content == b'{"code":"E20001","message":"Invalid value is specified for targetServices."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_not_exists_service_request_resource(self, config_file_backup, mocker):
        # no "serviceSetRequestResources" parameter (not required) in request body
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": [],
            "requestID": "AAAAA",
            "colocateGroups": {},
            "services": [],
            "targetServices": [],
        }

        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 1

        # check response.status_code is 202
        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_error_case_invalid_service_request_resource(self, config_file_backup, mocker):
        # in case return_value is 0. Invalid "serviceSetRequestResources" parameter in request body.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        # set value of "serviceName" to inproper type
        copy_sample = deepcopy(serviceSetRequestResources_sample)
        serviceSetRequestResources_sample_local_0 = copy_sample[0]
        serviceSetRequestResources_sample_local = [serviceSetRequestResources_sample_local_0]
        del serviceSetRequestResources_sample_local[0]["serviceRequestResources"][0]["serviceName"]
        serviceSetRequestResources_sample_local[0]["serviceRequestResources"][0]["serviceName"] = True

        request_json = {
            "resourceGroupIDs": [],
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample_local,
            "colocateGroups": colocateGroups_sample,
            "services": [],
            "targetServices": [],
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 0

        assert response.status_code == HTTPStatus.BAD_REQUEST.value
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for serviceSetRequestResources."}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_not_exists_colocate_groups(self, config_file_backup, mocker):
        # no "colocateGroups" parameter (not required) in request body
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "resourceGroupIDs": [],
            "requestID": "AAAAA",
            "serviceSetRequestResources": [],
            "services": [],
            "targetServices": [],
        }

        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 1

        # check response.status_code is 202
        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_error_case_invalid_colocate_groups(self, config_file_backup, mocker):
        # in case return_value is 0. Invalid "colocateGroups" parameter in request body.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        # set value of "colocateGroups" to inproper type
        colocateGroups_sample_local = deepcopy(colocateGroups_sample)
        del colocateGroups_sample_local["denyGroups"][0]["name"]
        colocateGroups_sample_local["denyGroups"][0]["name"] = True

        request_json = {
            "resourceGroupIDs": [],
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample_local,
            "services": [],
            "targetServices": [],
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        # check number of times request_design() is called
        assert mo.call_count == 0

        assert response.status_code == HTTPStatus.BAD_REQUEST.value
        assert response.content == b'{"code":"E20001","message":"Invalid value is specified for colocateGroups."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_specified_true_no_condition(self, config_file_backup, mocker):
        # in case return_value is 0. Check specified resource group IDs and noCondition is True.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": True,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is True
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_post_design_normal_case_specified_false_no_condition(self, config_file_backup, mocker):
        # in case return_value is 0. Check specified resource group IDs and noCondition is False.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_post_design_normal_case_not_specified_no_condition(self, config_file_backup, mocker):
        # in case return_value is 0. Check specified resource group IDs and noCondition is not specified.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            #            "noCondition": False,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_post_design_error_case_not_bool_no_condition(self, config_file_backup, mocker):
        # in case return_value is 0. Invalid "noCondition" parameter in request body.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        request_json = {
            "resourceGroupIDs": ["123"],
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": "string",
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 400
        assert b'"code":"E20001"' in response.content
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_post_design_normal_case_specified_true_partial_design(self, config_file_backup, mocker):
        # in calse return_value is 0. Check specified resource group IDs and partialDesign is True.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_post_design_normal_case_specified_false_partial_design(self, config_file_backup, mocker):
        # in case return_value is 0. Check specified resource group IDs and partialDesign is False.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": False,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is False

    def test_post_design_normal_not_specified_partial_design(self, config_file_backup, mocker):
        # in case return_value is 0. Check specified resource group IDs and partialDesign is not specified.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "1111",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        layoutdesign_server.main()
        request_json = {
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "colocateGroups": colocateGroups_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            # "partialDesign": True,
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 202
        assert response.content == b'{"designID":"1111"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

        # check number of times request_design() is called
        assert mo.call_count == 1
        # check args to request_design()
        # check value of "serviceSetRequestResources"
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        # check value of "colocateGroups"
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "string"
        # check value of "services"
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # check value of "tartetServices"
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # check value of "requestID"
        assert mo.call_args[0][5] == "AAAAA"
        # check value of "design_engine"
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_post_design_error_case_partial_design_is_not_bool(self, config_file_backup, mocker):
        # in case return_value is 0. Invalid "partialDesign" parameter in request body.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        request_json = {
            "resourceGroupIDs": ["123"],
            "requestID": "AAAAA",
            "serviceSetRequestResources": serviceSetRequestResources_sample,
            "services": services_sample,
            "targetServices": target_services_sample,
            "noCondition": False,
            "partialDesign": "string",
        }
        response = client.post("/cdim/api/v1/layout-designs", json=request_json)

        assert response.status_code == 400
        assert b'"code":"E20001"' in response.content
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_put_design_normal_case(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CCC"},
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        response = client.put(
            "/cdim/api/v1/layout-designs/1234abcd?action=cancel",
        )

        assert response.status_code == 202
        assert response.content == b'{"status":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_put_design_normal_case_specified_design_engine(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CCC"},
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_engine"])
        response = client.put(
            "/cdim/api/v1/layout-designs/1234abcd?action=cancel&designEngine=sample_engine",
        )

        assert response.status_code == 202
        assert response.content == b'{"status":"CCC"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_put_design_error_case_not_exists_design_engine(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CCC"},
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])
        response = client.put(
            "/cdim/api/v1/layout-designs/1234abcd?action=cancel&designEngine=sample_design_engine_01",
        )

        assert response.status_code == 400
        assert response.content == b'{"code":"E20001","message":"The specified design engine does not exist."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_put_design_error_case_error_returned(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 3,
            "status_code": 500,
            "error_code": "E20003",
            "error_message": "error_message_data",
            "result": {"status": "CCC"},
        }
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        response = client.put(
            "/cdim/api/v1/layout-designs/1234abcd?action=cancel",
        )

        assert response.status_code == 500
        assert response.content == b'{"code":"E20003","message":"error_message_data"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_put_design_error_case_design_id_is_not_specified(self, config_file_backup, mocker):
        # in case designID is not specified by put
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CCC"},
        }
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        response = client.put(
            "/cdim/api/v1/layout-designs",
        )

        # return below from FastAPI
        assert response.status_code == 405
        assert response.content == b'{"detail":"Method Not Allowed"}'

    def test_put_design_error_case_action_is_not_specified(self, config_file_backup, mocker):
        # in case designID is not specified by put
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CCC"},
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        response = client.put(
            "/cdim/api/v1/layout-designs/1234abcd",
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Following query parameters are required. query name: action"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_put_design_error_case_invalid_action_value(self, config_file_backup, mocker):
        # in case designID is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CCC"},
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        response = client.put(
            "/cdim/api/v1/layout-designs/1234abcd?action=hogehoge",
        )

        assert response.status_code == 400
        assert (
            response.content
            == b'{"code":"E20001","message":"Invalid value is specified for query parameters. query name: action"}'
        )
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_delete_design_normal_case(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 204,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.delete_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        response = client.delete(
            "/cdim/api/v1/layout-designs/1234abcd",
        )

        assert response.status_code == 204
        assert response.content == b""
        # check number of times delete_design() is called
        assert mo.call_count == 1
        # check args to delete_design()
        # check value of "design_id"
        assert mo.call_args[0][2] == "1234abcd"

    def test_delete_design_normal_case_specified_design_engine(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 204,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.delete_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_engine"])
        response = client.delete(
            "/cdim/api/v1/layout-designs/1234abcd?designEngine=sample_engine",
        )

        assert response.status_code == 204
        assert response.content == b""
        # check number of times delete_design() is called
        assert mo.call_count == 1
        # check args to delete_design()
        # check value of "design_id"
        assert mo.call_args[0][2] == "1234abcd"

    def test_delete_design_error_case_not_exists_design_engine(self, config_file_backup, mocker):
        # in case return_value is 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 0,
            "status_code": 204,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.delete_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])
        response = client.delete(
            "/cdim/api/v1/layout-designs/1234abcd?designEngine=sample_design_engine_01",
        )

        assert response.status_code == 400
        assert response.content == b'{"code":"E20001","message":"The specified design engine does not exist."}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_delete_design_error_case_error_returned(self, config_file_backup, mocker):
        # in case return_value is other than 0
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        resp_dict = {
            "return_value": 3,
            "status_code": 500,
            "error_code": "E20003",
            "error_message": "error_message_data",
        }
        mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.delete_design",
            return_value=resp_dict,
        )
        mock_uvicorn = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        response = client.delete(
            "/cdim/api/v1/layout-designs/1234abcd",
        )

        assert response.status_code == 500
        assert response.content == b'{"code":"E20003","message":"error_message_data"}'
        assert response.charset_encoding == "utf-8"
        assert response.headers.get("X-Content-Type-Options") == "nosniff"

    def test_main_normal_case(self, config_file_backup, mocker):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mo = mocker.patch(
            "layoutdesign_server.layoutdesign_server.uvicorn.run",
        )
        layoutdesign_server.main()
        # check uvicorn.run() is called
        assert mo.call_count == 1

    def test_main_error_case_invalid_config_file_missing_required_parameter(self, config_file_backup, mocker, capfd):
        # in case required parameter is not specified
        # replace layoutdesign_config.yaml with dummy config file
        shutil.copy2(common_test.tests_dir("config/config_mis_req_01.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mo = mocker.patch(
            "layoutdesign_server.layoutdesign_server.uvicorn.run",
        )

        with pytest.raises(SystemExit) as e:
            layoutdesign_server.main()
        # check return value is 4
        assert e.value.code == 4
        out, err = capfd.readouterr()
        # check standard output is empty
        assert out == ""
        # check standard error output
        assert err.startswith(
            "E20004: Failed to load layoutdesign_config.yaml. 'layout_design' is a required property\n"
        )

        # check uvicorn.run() is not called
        assert mo.call_count == 0

    def test_main_error_case_invalid_config_file_log_dir_not_exist(self, config_file_backup, mocker):
        # in case required parameter is not specified
        # replace layoutdesign_config.yaml with dummy config file
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(
            common_test.tests_dir("config/log_config_dir_not_exist.yaml"),
            CONFIG_FILE,
        )

        mo = mocker.patch("layoutdesign_server.layoutdesign_server.uvicorn.run")
        with pytest.raises(SystemExit) as e:
            layoutdesign_server.main()
            # check return value is 6
            assert e.value.code == 6

        # check uvicorn.run() is not called
        assert mo.call_count == 0

    def test_main_normal_case_traceback_is_not_printed_after_server_stopped(self, config_file_backup, mocker):
        # preprocessing
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mo = mocker.patch(
            "layoutdesign_server.layoutdesign_server.uvicorn.run",
            side_effect=KeyboardInterrupt,
        )

        # run test
        layoutdesign_server.main()

        assert mo.call_count == 1

    def test_main_error_case_failed_plugin_process_exception(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mo = mocker.patch(
            "layoutdesign_server.layoutdesign_server.uvicorn.run",
        )
        mocker.patch.object(Plugin, "__init__", side_effect=PluginProcessException("error."))

        with pytest.raises(SystemExit) as e:
            layoutdesign_server.main()
        # check return value is 8
        assert e.value.code == 8
        out, err = capfd.readouterr()
        # check standard output is empty
        assert out == ""
        # check standard error output
        assert err == "E20008: Error has occurred related to the plugin file. Failed to load the plugin file. error.\n"

        # check uvicorn.run() is not called
        assert mo.call_count == 0

    def test_main_error_case_failed_plugin_exception(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mo = mocker.patch(
            "layoutdesign_server.layoutdesign_server.uvicorn.run",
        )
        mocker.patch.object(Plugin, "__init__", side_effect=Exception("other error."))

        with pytest.raises(SystemExit) as e:
            layoutdesign_server.main()
        # check return value is 8
        assert e.value.code == 8
        out, err = capfd.readouterr()
        # check standard output is empty
        assert out == ""
        # check standard error output
        assert (
            err
            == "E20008: Error has occurred related to the plugin file. Failed to load the plugin file. other error.\n"
        )

        # check uvicorn.run() is not called
        assert mo.call_count == 0

    def test_main_error_case_logger_initialization_failed(self, config_file_backup, mocker, capfd):
        # Replace config.yaml
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        mo = mocker.patch(
            "layoutdesign_server.layoutdesign_server.uvicorn.run",
        )
        mocker.patch.object(Logger, "__init__", side_effect=Exception("Failed in log initialization."))

        with pytest.raises(SystemExit) as e:
            layoutdesign_server.main()
        # Return value is 6
        assert e.value.code == 6
        out, err = capfd.readouterr()
        # check standard output is empty
        assert out == ""
        # check standard error output
        assert err == "E20006: Internal server error. Failed in log initialization.\n"

        # check uvicorn.run() is not called
        assert mo.call_count == 0
