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
"""Plugin Loader module"""

import importlib
import os
import sys

from common.exceptions import PluginProcessException

sys.path.append(os.path.abspath("."))


class Plugin:
    """
    Dynamically import Python scripts (*.py) in plugins directory.
    """

    PLUGINS_DIR = "plugins"

    def __init__(self, base: type):
        """Constructor

        Args:
            base (type): Base plugin class
        """
        self.base_class: type = base
        self.base_class_name: str = base.__name__
        self.plugins: list = []
        self.objs: list = []
        self.instance_names: set = set()
        self._import_plugins()

    def _get_plugin_names(self):
        """
        Return list of module names in the plugins directory
        """
        exclude_plugin_list: list = ["__init__.py", "base.py", "plugin_config_loader.py"]
        module_names: list = []

        current_directory = os.path.dirname(os.path.abspath(__file__))
        parent_directory = os.path.dirname(current_directory)
        plugin_directory = os.path.join(parent_directory, self.PLUGINS_DIR)

        for target_dir in os.listdir(plugin_directory):
            read_directory = os.path.join(plugin_directory, target_dir)
            if os.path.isdir(read_directory):
                for file in os.listdir(read_directory):
                    if file.endswith(".py") and file.startswith("plugin_") and file not in exclude_plugin_list:
                        module_names.append(self.PLUGINS_DIR + "." + target_dir + "." + os.path.splitext(file)[0])

        return module_names

    def _import_plugins(self):
        """Import modules in the plugins directory"""

        for module_name in self._get_plugin_names():
            module = importlib.import_module(module_name)
            # Assign only modules that inherit the Plugin base class
            plugin = getattr(module, self.base_class_name).__subclasses__()
            self.plugins += plugin

        # Create Plugin objects
        self.plugins = set(self.plugins)
        self._init_objs()

    def _init_objs(self):
        """Create class instances and return as a list of objects"""
        # Create instances of a loaded plugins
        try:
            for p in self.plugins:
                self.objs.append(p())
        except Exception as err:  # pragma: no cover
            raise PluginProcessException(err)

        self._check_duplicates()

    def request_design(self, engine_name: str, request_data: dict):
        """Call method of plugin's request_design

        Args:
            engine_name(str) : target design engine name
            request_data(dict): target request data
        """
        resp_engine = ""
        for obj in self.objs:
            if engine_name == obj.design_engine:
                resp_engine = obj.request_design(request_data)
        return resp_engine

    def get_design(self, engine_name: str, design_id: str):
        """get request for target design engine

        Args:
            engine_name (str): target design engine name
            design_id (str): target design id

        Returns:
            dict : get request's result
        """
        resp_engine = None
        for obj in self.objs:
            if engine_name == obj.design_engine:
                resp_engine = obj.get_design(design_id)
        return resp_engine

    def get_all_design(
        self, engine_name: str, fields: list, limit: int, offset: int, sort_by: str, order_by: str, status: list
    ):
        """get all request for target design engine

        Args:
            engine_name (str): target design engine name
            fields (list): Parameter to specify the items to retrieve
            limit (int): the number of records to retrieve
            offset (int): the starting point from which to start the retrieval of records
            sort_by (str): the attribute by which the records should be sorted
            order_by (str): whether records should be sorted in ascending or descending order
            status (list): the status value to filter your search records

        Returns:
            dict: get all request's result
        """
        resp_engine = None
        for obj in self.objs:
            if engine_name == obj.design_engine:
                resp_engine = obj.get_all_design(fields, limit, offset, sort_by, order_by, status)
        return resp_engine

    def cancel_design(self, engine_name: str, design_id: str):
        """cancel request for target design engine

        Args:
            engine_name (str): target design engine name
            design_id (str): target design id

        Returns:
            str: Return the design status after the state transition.
        """
        resp_engine = None
        for obj in self.objs:
            if engine_name == obj.design_engine:
                resp_engine = obj.cancel_design(design_id)
        return resp_engine

    def delete_design(self, engine_name: str, design_id: str):
        """delete request for target design engine

        Args:
            engine_name (str): target design engine name
            design_id (str): target design id

        """
        for obj in self.objs:
            if engine_name == obj.design_engine:
                obj.delete_design(design_id)

    def get_request_params(self, engine_name: str):
        """Get request params of target design engine

        Args:
            engine_name(str) : target design engine name
        """
        result_request_params = []
        for obj in self.objs:
            if engine_name == obj.design_engine:
                result_request_params = obj.request_params
        return result_request_params

    def _check_duplicates(self):
        """Check if design_engine parameter is duplicated

        Raises:
            PluginProcessException: Plugin file load process error.
        """
        seen = set()
        for obj in self.objs:
            if obj.design_engine in seen:
                message = "The value of the 'design_engine' parameter is duplicated."  # pragma: no cover
                raise PluginProcessException(message)  # pragma: no cover
            seen.add(obj.design_engine)

    def get_design_engines(self):
        """get all plugin's design engine parameter

        Returns:
            list: all plugin's design engine parameter value
        """
        result_design_engines = list()
        for obj in self.objs:
            result_design_engines.append(obj.design_engine)

        return result_design_engines

    def get_design_engines_info(self, default_design_engine: str):
        """Get design engine metadata for API and CLI responses.

        Args:
            default_design_engine (str): Default design engine name

        Returns:
            dict: Design engine metadata
        """
        result_design_engines = []
        for obj in self.objs:
            description = getattr(obj, "description", "")
            result_design_engines.append(
                {
                    "name": obj.design_engine,
                    "description": description,
                }
            )

        return {
            "count": len(result_design_engines),
            "defaultDesignEngine": default_design_engine,
            "designEngines": result_design_engines,
        }
