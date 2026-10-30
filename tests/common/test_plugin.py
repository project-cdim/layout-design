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
"""plugin.py test file"""

import os
import shutil

import pytest

from common.base import BaseDesignEnginePlugin
from common.plugin import Plugin
from common.request_params_enum import RequestParams
from tests import common_test

PLUGIN_FILE_PATH = "src/plugins"


class TestPlugin:

    @pytest.fixture(scope="class")
    def create_plugin_file_process(self):
        shutil.copytree(
            common_test.tests_dir("plugins/sample_design_engine_01"), PLUGIN_FILE_PATH + "/sample_design_engine_01"
        )
        shutil.copytree(common_test.tests_dir("plugins/test_engine"), PLUGIN_FILE_PATH + "/test_engine")
        yield
        shutil.rmtree(PLUGIN_FILE_PATH + "/sample_design_engine_01")
        shutil.rmtree(PLUGIN_FILE_PATH + "/test_engine")

    def test_get_plugin_names_normal_case(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # check _get_plugin_names()
            valid_plugins = [
                "plugins.sample_design_engine_01.plugin_sample_design_engine",
                "plugins.test_engine.plugin_test_engine",
            ]
            loaded_plugin_names = loader._get_plugin_names()
            for plugin_name in loaded_plugin_names:
                assert plugin_name in valid_plugins

            # Check number of loaded plugins
            assert len(loader.plugins) == 2
        except Exception as e:
            print(str(e))
            assert False

    def test_get_plugin_names_normal_case_directory_contains_files(self, mocker, create_plugin_file_process):
        shutil.copy2(os.path.join(common_test.tests_dir("plugins"), "test_yaml_file.yaml"), "src/plugins/")
        shutil.copy2(os.path.join(common_test.tests_dir("plugins"), "test_json_file.json"), "src/plugins/")
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # check _get_plugin_names()
            valid_plugins = [
                "plugins.sample_design_engine_01.plugin_sample_design_engine",
                "plugins.test_engine.plugin_test_engine",
            ]
            loaded_plugin_names = loader._get_plugin_names()
            for plugin_name in loaded_plugin_names:
                assert plugin_name in valid_plugins

            # Check number of loaded plugins
            assert len(loader.plugins) == 2
            os.remove("src/plugins/" + "test_yaml_file.yaml")
            os.remove("src/plugins/" + "test_json_file.json")
        except Exception as e:
            print(str(e))
            os.remove("src/plugins/" + "test_yaml_file.yaml")
            os.remove("src/plugins/" + "test_json_file.json")
            assert False

    def test_get_request_params_normal_case_sample_design_engine_01(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check _get_reqeust_params(design_engine)
            valid_design_engine = "sample_design_engine_01"
            valid_list = [
                RequestParams.TARGET_NODE_IDS,
                RequestParams.NODES,
                RequestParams.RESOURCES,
                RequestParams.REQUEST_ID,
                RequestParams.OPTION_FLAGS,
                RequestParams.SERVICE_SET_REQUEST_RESOURCES,
                RequestParams.SERVICES,
                RequestParams.POLICIES,
            ]
            result_list = loader.get_request_params(valid_design_engine)
            assert result_list == valid_list

        except Exception as e:
            print(str(e))
            assert False

    def test_request_design_normal_case_sample_design_engine_01(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "sample_design_engine_01"
            test_request_data = {}
            test_return_value = "76asdfsdfaiasofsdkjiasdfsae"
            mocker.patch(
                "plugins.sample_design_engine_01.plugin_sample_design_engine.SampleDesignEnginePlugin.request_design",
                return_value=test_return_value,
            )
            result = loader.request_design(valid_design_engine, test_request_data)
            assert result == "76asdfsdfaiasofsdkjiasdfsae"
        except Exception as e:
            print(str(e))
            assert False

    def test_request_design_normal_case_test_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "test_engine"
            test_request_data = {}
            test_return_value = "76asdfsdfaiasofsdkjiasdfsae"
            mocker.patch(
                "plugins.test_engine.plugin_test_engine.TestEnginePlugin.request_design",
                return_value=test_return_value,
            )
            result = loader.request_design(valid_design_engine, test_request_data)
            assert result == "76asdfsdfaiasofsdkjiasdfsae"
        except Exception as e:
            print(str(e))
            assert False

    def test_get_design_normal_case_sample_design_engine_01(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "sample_design_engine_01"
            test_return_value = {"design": {}, "conditions": {}, "procedures": []}
            mocker.patch(
                "plugins.sample_design_engine_01.plugin_sample_design_engine.SampleDesignEnginePlugin.get_design",
                return_value=test_return_value,
            )
            result = loader.get_design(valid_design_engine, "1234abcd")
            assert result == {"design": {}, "conditions": {}, "procedures": []}
        except Exception as e:
            print(str(e))
            assert False

    def test_get_design_normal_case_test_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "test_engine"
            test_return_value = {"design": {}, "conditions": {}, "procedures": []}
            mocker.patch(
                "plugins.test_engine.plugin_test_engine.TestEnginePlugin.get_design",
                return_value=test_return_value,
            )
            result = loader.get_design(valid_design_engine, "1234abcd")
            assert result == {"design": {}, "conditions": {}, "procedures": []}
        except Exception as e:
            print(str(e))
            assert False

    def test_get_all_design_normal_case_sample_design_engine_01(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "sample_design_engine_01"
            test_return_value = {"design": {}, "procedures": {}}
            mocker.patch(
                "plugins.sample_design_engine_01.plugin_sample_design_engine.SampleDesignEnginePlugin.get_all_design",
                return_value=test_return_value,
            )
            result = loader.get_all_design(valid_design_engine, None, None, None, None, None, None)
            assert result == {"design": {}, "procedures": {}}
        except Exception as e:
            print(str(e))
            assert False

    def test_get_all_design_normal_case_test_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "test_engine"
            test_return_value = {"design": {}, "procedures": {}}
            mocker.patch(
                "plugins.test_engine.plugin_test_engine.TestEnginePlugin.get_all_design",
                return_value=test_return_value,
            )
            result = loader.get_all_design(valid_design_engine, None, None, None, None, None, None)
            assert result == {"design": {}, "procedures": {}}
        except Exception as e:
            print(str(e))
            assert False

    def test_get_design_engines_normal_case(self, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = ["sample_design_engine_01", "test_engine"]
            result = loader.get_design_engines()
            assert set(result) == set(valid_design_engine)
        except Exception as e:
            print(str(e))
            assert False

    @pytest.mark.parametrize(
        "obj_pattern, expected_count, expected_engine_names",
        [
            ("all", 2, {"sample_design_engine_01", "test_engine"}),
            ("none", 0, set()),
            ("test_engine_only", 1, {"test_engine"}),
        ],
    )
    def test_get_design_engines_info_normal_case_count_pattern(
        self, create_plugin_file_process, obj_pattern, expected_count, expected_engine_names
    ):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            if obj_pattern == "none":
                loader.objs = []
            elif obj_pattern == "test_engine_only":
                loader.objs = [obj for obj in loader.objs if obj.design_engine == "test_engine"]

            result = loader.get_design_engines_info("test_engine")

            assert result["count"] == expected_count
            assert result["defaultDesignEngine"] == "test_engine"
            assert {engine_info["name"] for engine_info in result["designEngines"]} == expected_engine_names
            assert all("description" in engine_info for engine_info in result["designEngines"])

            if obj_pattern == "none":
                assert result["designEngines"] == []
            elif obj_pattern == "test_engine_only":
                assert result["designEngines"][0]["description"] == "Design engine for testing."
        except Exception as e:
            print(str(e))
            assert False

    def test_get_design_engines_info_description_attribute_is_used_when_present(self, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            result = loader.get_design_engines_info("test_engine")

            engine_map = {info["name"]: info["description"] for info in result["designEngines"]}
            # test_engine has description attribute, so the value of the attribute is used
            assert engine_map["test_engine"] == "Design engine for testing."
            # sample_design_engine_01 is missing description attribute
            assert engine_map["sample_design_engine_01"] == ""
        except Exception as e:
            print(str(e))
            assert False

    def test_cancel_design_normal_case_sample_design_engine_01(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            valid_design_engine = "sample_design_engine_01"
            test_return_value = "CANCELED"
            mocker.patch(
                "plugins.sample_design_engine_01.plugin_sample_design_engine.SampleDesignEnginePlugin.cancel_design",
                return_value=test_return_value,
            )
            result = loader.cancel_design(valid_design_engine, "1234abcd")
            assert result == "CANCELED"
        except Exception as e:
            print(str(e))
            assert False

    def test_cancel_design_normal_case_test_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            valid_design_engine = "test_engine"
            test_return_value = "CANCELED"
            mocker.patch(
                "plugins.test_engine.plugin_test_engine.TestEnginePlugin.cancel_design",
                return_value=test_return_value,
            )
            result = loader.cancel_design(valid_design_engine, "1234abcd")
            assert result == "CANCELED"
        except Exception as e:
            print(str(e))
            assert False

    def test_delete_design_normal_case_sample_design_engine_01(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            valid_design_engine = "sample_design_engine_01"
            mocker.patch(
                "plugins.sample_design_engine_01.plugin_sample_design_engine.SampleDesignEnginePlugin.delete_design"
            )
            loader.delete_design(valid_design_engine, "1234abcd")
        except Exception as e:
            print(str(e))
            assert False

    def test_delete_design_normal_case_test_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            valid_design_engine = "test_engine"
            mocker.patch("plugins.test_engine.plugin_test_engine.TestEnginePlugin.cancel_design")
            loader.delete_design(valid_design_engine, "1234abcd")
        except Exception as e:
            print(str(e))
            assert False
