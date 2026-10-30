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
import os
import shutil
import sys
from unittest import mock

import pytest

from common.exceptions import PluginProcessException
from common.logger import Logger
from common.plugin import Plugin
from layoutdesign import layoutdesign
from tests import common_test

os.chdir(common_test.run_dir())

CONFIG_FILE = "src/config/layoutdesign_config.yaml"
LOG_CONFIG_FILE = "src/config/layoutdesign_log_config.yaml"


class TestCommandLine:

    def test_command_get_design_engines_normal_case(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = ["layoutdesign", "get-design-engines"]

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

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        assert e.value.code == 0

        out, err = capfd.readouterr()
        assert (
            out
            == '{\n    "count": 1,\n    "defaultDesignEngine": "sample_design_engine",\n    "designEngines": [\n        {\n            "name": "sample_design_engine",\n            "description": "Sample Design Engine plugin"\n        }\n    ]\n}\n'
        )
        assert err == ""

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ("123", ["123"]),
            ("123,456", ["123", "456"]),
            ("", []),
            (",", []),
        ],
    )
    def test_command_req_normal_case_specified_rgid(self, data1, data2, config_file_backup, mocker):
        # specify --resource-group-id
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
            "--resource-group-id",
            data1,
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1
        # Arguments passed to request_design
        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] == data2
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_normal_case_not_specified_rgid(self, config_file_backup, mocker, capfd):
        # --resource-group-id is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Request was successful. Start designing.\ndesignID = xxxxxxxxx\n"
        # There is no standard error output
        assert err == ""

        # The number of times request_design has been called
        assert mo.call_count == 1
        # Arguments passed to request_design
        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_normal_case_specified_design_engine(self, config_file_backup, mocker, capfd):
        # specify --design-engine
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
            "--design-engine",
            "sample_design_engine000",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine000"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Request was successful. Start designing.\ndesignID = xxxxxxxxx\n"
        # There is no standard error output
        assert err == ""

        # The number of times request_design has been called
        assert mo.call_count == 1
        # Arguments passed to request_design
        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine000"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_normal_case_not_exists_design_engine(self, config_file_backup, mocker, capfd):
        # specify --design-engine that does not exist
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
            "--design-engine",
            "sample_design_engine_01",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        #  Return value is 1
        assert e.value.code == 1
        # The number of times request_design has been called
        assert mo.call_count == 0

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Ensure that there is no standard error output
        assert err == "E20001: The specified design engine does not exist.\n"

    def test_command_req_normal_case_specified_no_condition(self, config_file_backup, mocker):
        # TEST1
        # --no-condition is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
            "--no-condition",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1
        # Arguments passed to request_design
        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is True
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

        # TEST2
        # --no-condition is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1
        # Arguments passed to request_design
        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_normal_case_specified_overall_design(self, config_file_backup, mocker):
        # TEST1
        # --overall-design is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
            "--overall-design",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1
        # Arguments passed to request_design
        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is False

        # TEST2
        # --overall-design is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1
        # Arguments passed to request_design
        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_add_arguments_normal_case_not_specified_service_list(self, config_file_backup, mocker):
        # --service-list is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            #            "--service-list",
            #            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1

        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3] == []
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_add_arguments_normal_case_not_specified_target_service_list(self, config_file_backup, mocker):
        # --target-service-list is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            # "--target-service-list",
            # "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1

        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4] == []
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_add_arguments_normal_case_not_specified_request_resource(self, config_file_backup, mocker):
        # --request-resource is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            # "--request-resource",
            # "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1

        # --request-resource
        assert mo.call_args[0][1] == []
        assert mo.call_args[0][2] == {}
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == ""
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_error_case_returned_500_error(self, config_file_backup, mocker, capfd):
        # return value of request_design() is non-zer
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 3,
            "status_code": 500,
            "error_code": "E20003",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 3
        assert e.value.code == 3
        # The number of times request_design has been called
        assert mo.call_count == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20003: error_message_data\n"

    def test_command_req_error_case_not_exists_request_resource_file(self, config_file_backup, capfd):
        # The file specified with -request-resource is not found
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res_XXXX.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Specified file not found: --request-resource.\n"

    def test_command_req_error_case_not_exists_service_list_file(self, config_file_backup, capfd):
        # The file specified with --service-list is not found.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list_XXXX.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Specified file not found: --service-list.\n"

    def test_command_req_error_case_not_exists_target_service_list_file(self, config_file_backup, capfd):
        # The file specified with --service-list is not found.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list_XXXX.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Specified file not found: --target-service-list.\n"

    def test_command_req_error_case_not_json_request_resource_file(self, config_file_backup, capfd):
        # The file specified with --request-resource is not in JSON format.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res_no_json.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20002: Invalid --request-resource. Not in JSON format.\n"

    def test_command_req_error_case_not_json_service_list_file(self, config_file_backup, capfd):
        # The file specified with --service-list is not in JSON format.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list_no_json.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20002: Invalid --service-list. Not in JSON format.\n"

    def test_command_req_error_case_not_json_target_service_list_file(self, config_file_backup, capfd):
        # The file specified with --target-service-list is not in JSON format.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list_no_json.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20002: Invalid --target-service-list. Not in JSON format.\n"

    def test_command_req_error_case_load_error_service_list_file(self, config_file_backup, mocker, capfd):
        # An error occurred while reading the file specified with --service-list
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        mocker.patch("json.load", side_effect=Exception("json.load Exception"))  # Exception
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20002: Invalid --service-list.\n"

    def test_command_req_error_case_load_error_target_service_list_file(self, config_file_backup, mocker, capfd):
        # An error occurred while reading the file specified with --target-service-list
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        mocker.patch("json.load", side_effect=[None, Exception("json.load Exception")])  # Exception
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20002: Invalid --target-service-list.\n"

    def test_command_req_error_case_load_error_request_resource_file(self, config_file_backup, mocker, capfd):
        # An error occurred while reading the file specified with --request-resource.
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        mocker.patch("json.load", side_effect=[None, None, Exception("json.load Exception")])  # Exception
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20002: Invalid --request-resource.\n"

    def test_command_req_error_case_not_exists_service_request_resources(self, config_file_backup, capfd, mocker):
        # The key serviceSetRequestResources is missing in the file specified with --request-resource
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res_no_serviceRequestResources.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1

        # --request-resource
        assert mo.call_args[0][1] == []
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_error_case_not_exists_colocate_groups(self, config_file_backup, capfd, mocker):
        # The key colocateGroups is missing in the file specified with --request-resource
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res_no_colocateGroups.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1

        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2] == {}
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == "AAAAA"
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_error_case_not_exists_requestID(self, config_file_backup, capfd, mocker):
        # The key requestID is missing in the file specified with --request-resource
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res_no_requestID.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]

        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "designID": "xxxxxxxxx",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        # The number of times request_design has been called
        assert mo.call_count == 1

        # --request-resource
        assert mo.call_args[0][1][0]["serviceRequestResources"][0]["shareService"] is True
        assert mo.call_args[0][2]["denyGroups"][0]["id"] == "<denyGroups ID>"
        # --service-list
        assert mo.call_args[0][3][0]["description"] == "<description>"
        # --target-service-list
        assert mo.call_args[0][4][0]["description"] == "<description>"
        # requestID
        assert mo.call_args[0][5] == ""
        # --design-engine
        assert mo.call_args[0][6] == "sample_design_engine"
        # --resouce-group-engine
        assert mo.call_args[0][7] is None
        # --no-condition
        assert mo.call_args[0][8] is False
        # partialDesign is True or --overall-design is not specified
        assert mo.call_args[0][9] is True

    def test_command_req_error_case_not_string_requestID(self, config_file_backup, capfd):
        # The requestId in the file specified with --request-resource is not a string
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res requestId_is_not_string.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Invalid value is specified for requestID.\n"

    @pytest.mark.parametrize(
        "data1",
        [
            ("123,123"),
            ("123,456,456"),
        ],
    )
    def test_command_req_error_case_invalid_rgid(self, data1, config_file_backup, capfd, mocker):
        # The type of the value specified with --resource-group-id is invalid
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--resource-group-id",
            data1,
            "--no-condition",
            "--overall-design",
        ]
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()

        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Invalid value is specified: --resource-group-id.\n"

    def test_command_req_error_case_invalid_service_request_resources(self, config_file_backup, capfd):
        # The serviceName in the file specified with --request-resource is not a string
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res_serviceName_is_not_string.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Invalid value is specified for serviceSetRequestResources.\n"

    def test_command_req_error_case_invalid_denygroups_name(self, config_file_backup, capfd):
        # The name of denyGroups in the file specified with --request-resource is not a string
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res_denyGroups_name_is_not_string.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Invalid value is specified for colocateGroups.\n"

    def test_command_req_error_case_invalid_service_list(self, config_file_backup, capfd):
        # The serviceName in the file specified with --service-list is not a string
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list_serviceName_is_not_string.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Invalid value is specified for services.\n"

    def test_command_req_error_case_invalid_target_service_list(self, config_file_backup, capfd):
        # The serviceName in the file specified with --target-service-list is not a string
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "request",
            "--request-resource",
            "tests/layoutdesign/req_res.txt",
            "--service-list",
            "tests/layoutdesign/ser_list.txt",
            "--target-service-list",
            "tests/layoutdesign/tar_ser_list_serviceName_is_not_string.txt",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20001: Invalid value is specified for targetServices.\n"

    def test_command_get_normal_case_not_specified_output(self, config_file_backup, mocker, capfd):
        # --output is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-id",
            "1a2b3c",
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == '{\n    "data": "BBB",\n    "data2": "CCC",\n    "designID": "1a2b3c"\n}\n'
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"
        # --fields
        assert mo.call_args[0][3]["fields"] is None
        # --fields
        assert mo.call_args[0][3]["limit"] == 100

    def test_command_get_normal_case_specified_output(self, config_file_backup, mocker, capfd):
        # --output is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-id",
            "1a2b3c",
            "--output",
            "output_file01.txt",
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        m = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with mock.patch("layoutdesign.layoutdesign.open", mock.mock_open()) as mo:
            with pytest.raises(SystemExit) as e:
                layoutdesign.main()
            # Return value is 0
            assert e.value.code == 0
            # The content output to the file
            mo().write.assert_any_call("{")
            mo().write.assert_any_call("\n    ")
            mo().write.assert_any_call('"data"')
            mo().write.assert_any_call(": ")
            mo().write.assert_any_call('"BBB"'),
            mo().write.assert_any_call(",\n    "),
            mo().write.assert_any_call('"data2"'),
            mo().write.assert_any_call(": "),
            mo().write.assert_any_call('"CCC"'),
            mo().write.assert_any_call(",\n    "),
            mo().write.assert_any_call('"designID"'),
            mo().write.assert_any_call(": "),
            mo().write.assert_any_call('"1a2b3c"'),
            mo().write.assert_any_call("\n"),
            mo().write.assert_any_call("}")

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Success.\n"
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert m.call_count == 1

        # Post-processing: Delete the created output_file01.txt
        if os.path.exists("output_file01.txt"):
            os.remove("output_file01.txt")

    def test_command_get_error_case_specified_output_directory(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-id",
            "1a2b3c",
            "--output",
            "tests",  # Specify the directory
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        m = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1
        # Verify the content output to the file

        # The number of times get_design has been called
        assert m.call_count == 0

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # The content of the standard error output
        assert err == "E20001: Output path points to a directory.\n"

        # Post-processing: Delete the created output_file01.txt
        if os.path.exists("output_file01.txt"):
            os.remove("output_file01.txt")

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ("design", {"fields": ["design"]}),
            ("conditions", {"fields": ["conditions"]}),
            ("procedures", {"fields": ["procedures"]}),
            ("design,conditions", {"fields": ["design", "conditions"]}),
            ("design,procedures", {"fields": ["design", "procedures"]}),
            ("conditions,procedures", {"fields": ["conditions", "procedures"]}),
            (
                "design,conditions,procedures",
                {"fields": ["design", "conditions", "procedures"]},
            ),
        ],
    )
    def test_command_get_normal_case_specified_fields(self, data1, data2, config_file_backup, mocker, capfd):
        # --fields is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--fields",
            data1,
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == '{\n    "data": "BBB",\n    "data2": "CCC"\n}\n'
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --fields
        assert mo.call_args[0][3]["fields"] == data2["fields"]

    @pytest.mark.parametrize(
        "data1",
        [
            (""),
            ("aaaa"),
            ("design,bbbb"),
            ("design,design"),
            ("design,conditions,procedures,cccc"),
        ],
    )
    def test_command_get_error_case_specified_fields(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --fields
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--fields",
            data1,
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is no standard error output
        assert err == "E20001: Invalid value is specified: --fields.\n"

        # The number of times get_design has been called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1, data2",
        [("1", {"limit": 1}), ("100", {"limit": 100})],
    )
    def test_command_get_normal_case_specified_limit(self, data1, data2, config_file_backup, mocker, capfd):
        # --limit is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--limit",
            data1,
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == '{\n    "data": "BBB",\n    "data2": "CCC"\n}\n'
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] is None
        # --fields
        assert mo.call_args[0][3]["fields"] is None
        # --fields
        assert mo.call_args[0][3]["limit"] == data2["limit"]

    @pytest.mark.parametrize(
        "data1",
        [
            ("0"),
            ("-1"),
        ],
    )
    def test_command_get_error_case_specified_limit(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --limit
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--limit",
            data1,
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is standard error output
        assert err == "E20001: Invalid value is specified: --limit.\n"

        # The number of times get_design has been called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [(""), ("aaa"), ("0.01")],
    )
    def test_command_get_error_case_specified_limit_float_value(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --limit
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--limit",
            data1,
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        # The number of times request_design has been called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1, data2",
        [("0", {"offset": 0}), ("1", {"offset": 1})],
    )
    def test_command_get_normal_case_specified_offset(self, data1, data2, config_file_backup, mocker, capfd):
        # --offset is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--offset",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert (
            out
            == '{\n    "count": 1,\n    "totalCount": 1,\n    "design": [\n        {\n            "id": "12345",\n            "status": "COMPLETED"\n        }\n    ]\n}\n'
        )
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] is None
        # --fields
        assert mo.call_args[0][3]["fields"] is None
        # --fields
        assert mo.call_args[0][3]["limit"] == 100
        # --offset
        assert mo.call_args[0][3]["offset"] == data2["offset"]

    @pytest.mark.parametrize(
        "data1",
        [
            ("-1"),
        ],
    )
    def test_command_get_error_case_specified_offset(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --offset
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--offset",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is standard error output
        assert err == "E20001: Invalid value is specified: --offset.\n"

        # The number of times get_design has been called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1",
        [(""), ("aaa"), ("0.01")],
    )
    def test_command_get_error_case_specified_offset_float_value(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --offset
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--offset",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=[""])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 2
        assert e.value.code == 2

        # The number of times request_design has been called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1, data2",
        [("startedAt", {"sort_by": "startedAt"}), ("endedAt", {"sort_by": "endedAt"})],
    )
    def test_command_get_normal_case_specified_sort_by(self, data1, data2, config_file_backup, mocker, capfd):
        # --sort-by is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--sort-by",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert (
            out
            == '{\n    "count": 1,\n    "totalCount": 1,\n    "design": [\n        {\n            "id": "12345",\n            "status": "COMPLETED"\n        }\n    ]\n}\n'
        )
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] is None
        # --fields
        assert mo.call_args[0][3]["fields"] is None
        # --fields
        assert mo.call_args[0][3]["limit"] == 100
        # --offset
        assert mo.call_args[0][3]["offset"] == 0
        # --sort-by
        assert mo.call_args[0][3]["sort_by"] == data2["sort_by"]

    @pytest.mark.parametrize(
        "data1",
        [
            (""),
            ("1"),
            ("aaaa"),
            ("startedAt,startedAt"),
            ("startedAt,endedAt"),
        ],
    )
    def test_command_get_error_case_specified_sort_by(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --sort-by
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--sort-by",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is no standard error output
        assert err == "E20001: Invalid value is specified: --sort-by.\n"

        # The number of times get_design has been called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1, data2",
        [("desc", {"order_by": "desc"}), ("asc", {"order_by": "asc"})],
    )
    def test_command_get_normal_case_specified_order_by(self, data1, data2, config_file_backup, mocker, capfd):
        # --order-by is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--order-by",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert (
            out
            == '{\n    "count": 1,\n    "totalCount": 1,\n    "design": [\n        {\n            "id": "12345",\n            "status": "COMPLETED"\n        }\n    ]\n}\n'
        )
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] is None
        # --fields
        assert mo.call_args[0][3]["fields"] is None
        # --fields
        assert mo.call_args[0][3]["limit"] == 100
        # --offset
        assert mo.call_args[0][3]["offset"] == 0
        # --sort-by
        assert mo.call_args[0][3]["sort_by"] == "startedAt"
        # --order-by
        assert mo.call_args[0][3]["order_by"] == data2["order_by"]

    @pytest.mark.parametrize(
        "data1",
        [(""), ("1"), ("aaaa"), ("desc,asc"), ("desc,desc")],
    )
    def test_command_get_error_case_specified_order_by(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --order-by
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--order-by",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is no standard error output
        assert err == "E20001: Invalid value is specified: --order-by.\n"

        # The number of times get_design has been called
        assert mo.call_count == 0

    @pytest.mark.parametrize(
        "data1, data2",
        [
            ("COMPLETED", ["COMPLETED"]),
            ("IN_PROGRESS", ["IN_PROGRESS"]),
            ("FAILED", ["FAILED"]),
            ("CANCELED", ["CANCELED"]),
            ("CANCELING", ["CANCELING"]),
            ("COMPLETED, IN_PROGRESS", ["COMPLETED", "IN_PROGRESS"]),
            ("COMPLETED, FAILED", ["COMPLETED", "FAILED"]),
            ("COMPLETED, CANCELED", ["COMPLETED", "CANCELED"]),
            ("COMPLETED, CANCELING", ["COMPLETED", "CANCELING"]),
            ("IN_PROGRESS, FAILED", ["IN_PROGRESS", "FAILED"]),
            ("IN_PROGRESS, CANCELED", ["IN_PROGRESS", "CANCELED"]),
            ("IN_PROGRESS, CANCELING", ["IN_PROGRESS", "CANCELING"]),
            ("FAILED, CANCELED", ["FAILED", "CANCELED"]),
            ("FAILED, CANCELING", ["FAILED", "CANCELING"]),
            ("CANCELED, CANCELING", ["CANCELED", "CANCELING"]),
            ("COMPLETED, IN_PROGRESS, FAILED", ["COMPLETED", "IN_PROGRESS", "FAILED"]),
            (
                "COMPLETED, IN_PROGRESS, CANCELED",
                ["COMPLETED", "IN_PROGRESS", "CANCELED"],
            ),
            (
                "COMPLETED, IN_PROGRESS, CANCELING",
                ["COMPLETED", "IN_PROGRESS", "CANCELING"],
            ),
            ("COMPLETED, FAILED, CANCELED", ["COMPLETED", "FAILED", "CANCELED"]),
            ("COMPLETED, FAILED, CANCELING", ["COMPLETED", "FAILED", "CANCELING"]),
            ("COMPLETED, CANCELED, CANCELING", ["COMPLETED", "CANCELED", "CANCELING"]),
            ("IN_PROGRESS, FAILED, CANCELED", ["IN_PROGRESS", "FAILED", "CANCELED"]),
            ("IN_PROGRESS, FAILED, CANCELING", ["IN_PROGRESS", "FAILED", "CANCELING"]),
            (
                "IN_PROGRESS, CANCELED, CANCELING",
                ["IN_PROGRESS", "CANCELED", "CANCELING"],
            ),
            ("FAILED, CANCELED, CANCELING", ["FAILED", "CANCELED", "CANCELING"]),
            (
                "COMPLETED, IN_PROGRESS, FAILED, CANCELED",
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELED"],
            ),
            (
                "COMPLETED, IN_PROGRESS, FAILED, CANCELING",
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELING"],
            ),
            (
                "COMPLETED, IN_PROGRESS, CANCELED, CANCELING",
                ["COMPLETED", "IN_PROGRESS", "CANCELED", "CANCELING"],
            ),
            (
                "COMPLETED, FAILED, CANCELED, CANCELING",
                ["COMPLETED", "FAILED", "CANCELED", "CANCELING"],
            ),
            (
                "IN_PROGRESS, FAILED, CANCELED, CANCELING",
                ["IN_PROGRESS", "FAILED", "CANCELED", "CANCELING"],
            ),
            (
                "COMPLETED, IN_PROGRESS, FAILED, CANCELED, CANCELING",
                ["COMPLETED", "IN_PROGRESS", "FAILED", "CANCELED", "CANCELING"],
            ),
        ],
    )
    def test_command_get_normal_case_specified_status(self, data1, data2, config_file_backup, mocker, capfd):
        # --status is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--status",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert (
            out
            == '{\n    "count": 1,\n    "totalCount": 1,\n    "design": [\n        {\n            "id": "12345",\n            "status": "COMPLETED"\n        }\n    ]\n}\n'
        )
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] is None
        # --fields
        assert mo.call_args[0][3]["fields"] is None
        # --fields
        assert mo.call_args[0][3]["limit"] == 100
        # --offset
        assert mo.call_args[0][3]["offset"] == 0
        # --sort-by
        assert mo.call_args[0][3]["sort_by"] == "startedAt"
        # --order-by
        assert mo.call_args[0][3]["order_by"] == "desc"
        # --status
        assert mo.call_args[0][3]["status"] == data2

    @pytest.mark.parametrize(
        "data1",
        [
            (""),
            ("aaaa"),
            ("COMPLETED, COMPLETED"),
            ("COMPLETED, aaa"),
            ("COMPLETED, IN_PROGRESS, aaa"),
            ("COMPLETED, IN_PROGRESS, FAILED, aaa"),
            ("COMPLETED, IN_PROGRESS, FAILED, CANCELING, aaa"),
            ("COMPLETED, IN_PROGRESS, FAILED, CANCELING, CANCELED, aaa"),
        ],
    )
    def test_command_get_error_case_specified_status(self, data1, config_file_backup, mocker, capfd):
        # An invalid value is specified for --status
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--status",
            data1,
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is no standard error output
        assert err == "E20001: Invalid value is specified: --status.\n"

        # The number of times get_design has been called
        assert mo.call_count == 0

    def test_add_arguments_normal_case_not_specified_design_id(self, config_file_backup, mocker, capfd):
        # --design-id is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            #            "--design-id",
            #            "1a2b3c",
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"count": 1, "design": [{"id": "12345", "status": "COMPLETED"}]},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert (
            out
            == '{\n    "count": 1,\n    "design": [\n        {\n            "id": "12345",\n            "status": "COMPLETED"\n        }\n    ]\n}\n'
        )
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1

        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] is None

    def test_add_arguments_error_case_specified_design_id_blank(self, config_file_backup, mocker, capfd):
        # An invalid value is specified for --fields
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-id",
            "",
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is no standard error output
        assert err == "E20001: Invalid value is specified: --design-id.\n"

        # The number of times get_design has been called
        assert mo.call_count == 0

    def test_command_get_error_case_raise_error(self, config_file_backup, mocker, capfd):
        # Return_value is not zero
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-id",
            "1a2b3c",
        ]
        resp_dict = {
            "return_value": 4,
            "status_code": 500,
            "error_code": "E20004",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 4
        assert e.value.code == 4

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # There is no standard error output
        assert err == "E20004: error_message_data\n"

        # The number of times get_design has been called
        assert mo.call_count == 1

    def test_command_get_error_case_file_write(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-id",
            "1a2b3c",
            "--output",
            "output_file01.txt",
        ]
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
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with mock.patch("layoutdesign.layoutdesign.open", mock.mock_open()) as m:
            m.return_value.write.side_effect = IOError("write error")
            with pytest.raises(SystemExit) as e:
                layoutdesign.main()
            # Return value is 6
            assert e.value.code == 6

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20006: Internal server error.\n"

        # The number of times get_design has been called
        assert mo.call_count == 1

    def test_command_get_normal_case_specified_design_engine(self, config_file_backup, mocker, capfd):
        # --status is specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-engine",
            "sample_design_engine000",
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {
                "count": 1,
                "totalCount": 1,
                "design": [{"id": "12345", "status": "COMPLETED"}],
            },
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine000"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert (
            out
            == '{\n    "count": 1,\n    "totalCount": 1,\n    "design": [\n        {\n            "id": "12345",\n            "status": "COMPLETED"\n        }\n    ]\n}\n'
        )
        # There is no standard error output
        assert err == ""

        # The number of times get_design has been called
        assert mo.call_count == 1
        # The arguments passed to get_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine000"
        # --design-id
        assert mo.call_args[0][2] is None
        # --fields
        assert mo.call_args[0][3]["fields"] is None
        # --fields
        assert mo.call_args[0][3]["limit"] == 100
        # --offset
        assert mo.call_args[0][3]["offset"] == 0
        # --sort-by
        assert mo.call_args[0][3]["sort_by"] == "startedAt"
        # --order-by
        assert mo.call_args[0][3]["order_by"] == "desc"

    def test_command_get_error_case_not_exists_design_engine(self, config_file_backup, mocker, capfd):
        # Return_value is not zero
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "get",
            "--design-engine",
            "sample_design_engine_01",
        ]
        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        #  Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # There is no standard error output
        assert err == "E20001: The specified design engine does not exist.\n"

    def test_command_cancel_normal_case_status_code_200(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "cancel",
            "--design-id",
            "1a2b3c",
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CANCELED"},
            "status": "CANCELED",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Success.\nstatus = CANCELED\n"
        # There is no standard error output
        assert err == ""

        # The number of times put_design was called
        assert mo.call_count == 1
        # The arguments passed to put_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"

    def test_command_cancel_normal_case_status_code_202(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "cancel",
            "--design-id",
            "1a2b3c",
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CANCELING"},
            "status": "CANCELING",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Success.\nstatus = CANCELING\n"
        # There is no standard error output
        assert err == ""

        # The number of times put_design was called
        assert mo.call_count == 1
        # The arguments passed to put_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"

    def test_command_cancel_normal_case_specified_design_engine(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "cancel",
            "--design-id",
            "1a2b3c",
            "--design-engine",
            "sample_design_engine000",
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 202,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CANCELING"},
            "status": "CANCELING",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine000"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Success.\nstatus = CANCELING\n"
        # There is no standard error output
        assert err == ""

        # The number of times put_design was called
        assert mo.call_count == 1
        # The arguments passed to put_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine000"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"

    def test_command_cancel_error_case_designID_empty(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "cancel",
            "--design-id",
            "",
        ]
        resp_dict = {
            "return_value": 0,
            "status_code": 200,
            "error_code": "error_code_data",
            "error_message": "error_message_data",
            "result": {"status": "CANCELED"},
            "status": "CANCELED",
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is no standard error output
        assert err == "E20001: Invalid value is specified: --design-id.\n"

        # The number of times put_design was called
        assert mo.call_count == 0

    def test_command_cancel_error_case_not_exists_design_engine(self, config_file_backup, mocker, capfd):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "cancel",
            "--design-id",
            "1a2b3c",
            "--design-engine",
            "sample_design_engine_01",
        ]

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        #  Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # There is no standard error output
        assert err == "E20001: The specified design engine does not exist.\n"

    def test_command_cancel_error_case_no_standard_output(self, config_file_backup, mocker, capfd):
        # Return_value is not zero
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "cancel",
            "--design-id",
            "1a2b3c",
        ]
        resp_dict = {
            "return_value": 4,
            "status_code": 500,
            "error_code": "E20004",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.put_design",
            return_value=resp_dict,
        )

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 4
        assert e.value.code == 4

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # There is no standard error output
        assert err == "E20004: error_message_data\n"

        # The number of times put_design was called
        assert mo.call_count == 1
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"

    def test_command_delete_normal_case(self, config_file_backup, mocker, capfd):
        # --output is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "delete",
            "--design-id",
            "1a2b3c",
        ]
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

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Success.\n"
        # There is no standard error output
        assert err == ""

        # The number of times delete_design was called
        assert mo.call_count == 1
        # The arguments passed to delete_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"

    def test_command_delete_normal_case_specified_design_engine(self, config_file_backup, mocker, capfd):
        # --output is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "delete",
            "--design-id",
            "1a2b3c",
            "--design-engine",
            "sample_design_engine000",
        ]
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

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine000"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 0

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == "Success.\n"
        # There is no standard error output
        assert err == ""

        # The number of times delete_design was called
        assert mo.call_count == 1
        # The arguments passed to delete_design
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine000"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"

    def test_command_delete_error_case_not_exists_design_engine(self, config_file_backup, mocker, capfd):
        # --output is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "delete",
            "--design-id",
            "1a2b3c",
            "--design-engine",
            "sample_design_engine_01",
        ]

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        #  Return value is 1
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # There is no standard error output
        assert err == "E20001: The specified design engine does not exist.\n"

    def test_command_delete_error_case_designID_empty(self, config_file_backup, mocker, capfd):
        # --output is not specified
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "delete",
            "--design-id",
            "",
        ]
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

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 0
        assert e.value.code == 1

        out, err = capfd.readouterr()
        # Check the contents of the standard output.
        assert out == ""
        # There is no standard error output
        assert err == "E20001: Invalid value is specified: --design-id.\n"

        # The number of times delete_design was called
        assert mo.call_count == 0

    def test_command_delete_error_case_no_standard_output(self, config_file_backup, mocker, capfd):
        # Return_value is not zero
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
            "delete",
            "--design-id",
            "1a2b3c",
        ]
        resp_dict = {
            "return_value": 4,
            "status_code": 500,
            "error_code": "E20004",
            "error_message": "error_message_data",
            "result": {"data": "BBB", "data2": "CCC"},
        }
        mo = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.delete_design",
            return_value=resp_dict,
        )

        mocker.patch.object(Plugin, "get_design_engines", return_value=["sample_design_engine"])

        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 4
        assert e.value.code == 4

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # There is no standard error output
        assert err == "E20004: error_message_data\n"

        # The number of times delete_design was called
        assert mo.call_count == 1
        # --design-engine
        assert mo.call_args[0][1] == "sample_design_engine"
        # --design-id
        assert mo.call_args[0][2] == "1a2b3c"

    def test_add_arguments_not_specified_subcommand(self, config_file_backup, mocker):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
        ]

        resp_dict = {}
        mo1 = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.get_design",
            return_value=resp_dict,
        )
        mo2 = mocker.patch(
            "common.layoutdesign_mgr.LayoutDesignMgr.request_design",
            return_value=resp_dict,
        )

        layoutdesign.main()
        # The number of times get_design has been called
        assert mo1.call_count == 0
        # The number of times request_design has been called
        assert mo2.call_count == 0

    def test_main_not_specified_required_field_in_the_config_file(self, config_file_backup, capfd):
        # Replace config.yaml
        shutil.copy2(common_test.tests_dir("config/config_mis_req_01.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
        ]
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 4
        assert e.value.code == 4

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err.startswith("E20004: Failed to load layoutdesign_config.yaml. 'layout_design' is a required property")

    def test_main_not_exist_log_dir_in_the_config_file(self, config_file_backup, capfd, mocker):
        # Replace config.yaml
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_dir_not_exist.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
        ]

        original_isdir = os.path.isdir

        def mock_isdir(path):
            if path == "/var/log/cdim":
                return False
            return original_isdir(path)

        mocker.patch("os.path.isdir", side_effect=mock_isdir)
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 4
        assert e.value.code == 4

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert (
            err == "E20004: Failed to load layoutdesign_log_config.yaml. Directory not found at path: /var/log/cdim\n"
        )

    def test_main_error_case_plugin_process_exception(self, config_file_backup, capfd, mocker):
        # Replace config.yaml
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
        ]
        mocker.patch.object(Plugin, "__init__", side_effect=PluginProcessException("error."))
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 8
        assert e.value.code == 8

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20008: Error has occurred related to the plugin file. Failed to load the plugin file. error.\n"

    def test_main_error_case_plugin_exception(self, config_file_backup, capfd, mocker):
        # Replace config.yaml
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
        ]
        mocker.patch.object(Plugin, "__init__", side_effect=Exception("other error."))
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 8
        assert e.value.code == 8

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == (
            "E20008: Error has occurred related to the plugin file. " "Failed to load the plugin file. other error.\n"
        )

    def test_main_error_case_logger_initialization_failed(self, config_file_backup, capfd, mocker):
        # Replace config.yaml
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        sys.argv = [
            "layoutdesign",
        ]
        mocker.patch.object(Logger, "__init__", side_effect=Exception("Logger initialization error"), return_value=None)
        with pytest.raises(SystemExit) as e:
            layoutdesign.main()
        # Return value is 6
        assert e.value.code == 6

        out, err = capfd.readouterr()
        # There is no standard output
        assert out == ""
        # Check the contents of the standard error output
        assert err == "E20006: Internal server error. Failed in log initialization.\n"
