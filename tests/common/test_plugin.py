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
        shutil.copytree(common_test.tests_dir("plugins/nec_engine"), PLUGIN_FILE_PATH + "/nec_engine")
        yield
        shutil.rmtree(PLUGIN_FILE_PATH + "/nec_engine")

    def test_get_plugin_names_normal_case(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # check _get_plugin_names()
            valid_plugins = ["plugins.nec_engine.plugin_nec_engine"]
            loaded_plugin_names = loader._get_plugin_names()
            for plugin_name in loaded_plugin_names:
                assert plugin_name in valid_plugins

            # Check number of loaded plugins
            assert len(loader.plugins) == 1
        except Exception as e:
            print(str(e))
            assert False

    def test_get_plugin_names_normal_case_directory_contains_files(self, mocker, create_plugin_file_process):
        shutil.copy2(os.path.join(common_test.tests_dir("plugins"), "test_yaml_file.yaml"), "src/plugins/")
        shutil.copy2(os.path.join(common_test.tests_dir("plugins"), "test_json_file.json"), "src/plugins/")
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # check _get_plugin_names()
            valid_plugins = ["plugins.nec_engine.plugin_nec_engine"]
            loaded_plugin_names = loader._get_plugin_names()
            for plugin_name in loaded_plugin_names:
                assert plugin_name in valid_plugins

            # Check number of loaded plugins
            assert len(loader.plugins) == 1
            os.remove("src/plugins/" + "test_yaml_file.yaml")
            os.remove("src/plugins/" + "test_json_file.json")
        except Exception as e:
            print(str(e))
            os.remove("src/plugins/" + "test_yaml_file.yaml")
            os.remove("src/plugins/" + "test_json_file.json")
            assert False

    def test_request_design_normal_case_nec_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "nec_engine"
            test_request_data = {}
            test_return_value = "76asdfsdfaiasofsdkjiasdfsae"
            mocker.patch(
                "plugins.nec_engine.plugin_nec_engine.NecEnginePlugin.request_design",
                return_value=test_return_value,
            )
            result = loader.request_design(valid_design_engine, test_request_data)
            assert result == "76asdfsdfaiasofsdkjiasdfsae"
        except Exception as e:
            print(str(e))
            assert False

    def test_get_design_normal_case_nec_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "nec_engine"
            test_return_value = {"design": {}, "conditions": {}, "procedures": []}
            mocker.patch(
                "plugins.nec_engine.plugin_nec_engine.NecEnginePlugin.get_design",
                return_value=test_return_value,
            )
            result = loader.get_design(valid_design_engine, "1234abcd")
            assert result == {"design": {}, "conditions": {}, "procedures": []}
        except Exception as e:
            print(str(e))
            assert False

    def test_get_all_design_normal_case_nec_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            # Check request_design(design_engine, dict)
            valid_design_engine = "nec_engine"
            test_return_value = {"design": {}, "procedures": {}}
            mocker.patch(
                "plugins.nec_engine.plugin_nec_engine.NecEnginePlugin.get_all_design",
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
            valid_design_engine = ["nec_engine"]
            result = loader.get_design_engines()
            assert set(result) == set(valid_design_engine)
        except Exception as e:
            print(str(e))
            assert False

    def test_cancel_design_normal_case_nec_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            valid_design_engine = "nec_engine"
            test_return_value = "CANCELED"
            mocker.patch(
                "plugins.nec_engine.plugin_nec_engine.NecEnginePlugin.cancel_design",
                return_value=test_return_value,
            )
            result = loader.cancel_design(valid_design_engine, "1234abcd")
            assert result == "CANCELED"
        except Exception as e:
            print(str(e))
            assert False

    def test_delete_design_normal_case_nec_engine(self, mocker, create_plugin_file_process):
        try:
            loader = Plugin(BaseDesignEnginePlugin)

            valid_design_engine = "nec_engine"
            mocker.patch("plugins.nec_engine.plugin_nec_engine.NecEnginePlugin.cancel_design")
            loader.delete_design(valid_design_engine, "1234abcd")
        except Exception as e:
            print(str(e))
            assert False
