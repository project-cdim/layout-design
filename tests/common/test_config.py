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
"""CLI related package tests"""

from src.common.config import BaseConfig


class DummyConig(BaseConfig):
    """Dummy class for testing ICommandLine"""

    def __init__(self) -> None:
        """Constructor. Pass package name and file name to the constructor of BaseConfig

        Args:
            package (str): The package name indicating the location of the configuration file
            file_name (str): The file name of the configuration file
        """

        super().__init__("tests.common", "test_config.yaml")

    @property
    def list_config(self):
        """Getter for the setting values of list_config

        Returns:
            list: The list of settings for list_config
        """
        return self._config["list_config"]

    @property
    def scalar_config(self):
        """Getter for the setting value of scalar_config

        Returns:
            str: The setting list for scalar_config
        """
        return self._config["scalar_config"]

    @property
    def object_config(self):
        """Getter for the setting values of object_config

        Returns:
            dict: The settings dict for object_config
        """
        return self._config["object_config"]


class TestDummyConig:
    """Tests for the abstract class used in command line interfaces"""

    def test_can_load_yaml_configuration_file(self):
        """Ensure that a yaml format configuration file can be loaded"""
        # arrange

        # act
        dummy_config = DummyConig()

        # assert
        assert type(dummy_config.list_config) is list
        assert dummy_config.list_config[0] == "list_val1"
        assert dummy_config.list_config[1] == "list_val2"
        assert type(dummy_config.scalar_config) is str
        assert dummy_config.scalar_config == "scalar_val"
        assert type(dummy_config.object_config) is dict
        assert dummy_config.object_config["obj1"] == "obj_val1"
        assert dummy_config.object_config["obj2"] == "obj_val2"
