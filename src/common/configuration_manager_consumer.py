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
"""Module for configuration manager and interaction with APIs."""

from common.api import BaseApiClient


class RequestConfigurationManager(BaseApiClient):
    """Class that executes the API providing configuration manager

    Args:
        BaseApiClient (class): Base class for API execution.
    """

    def __init__(
        self,
        logger: object,
        configuration_manager_uri: str,
        timeout_sec: int,
        server_connection_conf_interval: int,
        server_connection_conf_max_count: int,
    ) -> None:
        """Constructor

        Args:
            logger (object): Logger object
            configuration_manager_uri (str): Configuration manager URI
            timeout_sec (int): Timeout Duration
            server_connection_conf_interval(int): Server connection interval
            server_connection_conf_max_count(int): Server connection max count

        """
        super().__init__(logger, server_connection_conf_interval, server_connection_conf_max_count)
        self.uri = configuration_manager_uri
        self.timeout_sec = timeout_sec

    def get_resources(self, resource_group_id: list = None):
        """A method to retrieve a list of all resources

        Args:
            resource_group_id (list): When a resource group ID is specified,
                                      retrieve the resources for that group.
                                      If None is specified, retrieve all resources.

        Returns:
            json data: Resource list
        """
        uri = self.uri + "/resources"
        self.logger.info(
            f"Start request. uri:[{uri}], method:[GET], payload:[]",
        )

        if resource_group_id is not None:
            params = {"detail": "true", "resourceGroupID": resource_group_id}
        else:
            params = {"detail": "true"}

        return super()._get(uri=uri, params=params, timeout_sec=self.timeout_sec)

    def get_nodes(self):
        """A method to retrieve a list of all nodes

        Returns:
            json data: Node list
        """
        uri = self.uri + "/nodes"
        self.logger.info(
            f"Start request. uri:[{uri}], method:[GET], payload:[]",
        )

        return super()._get(uri=uri, params=None, timeout_sec=self.timeout_sec)
