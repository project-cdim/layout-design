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
"""Function Execution Module"""

import json
from http import HTTPStatus

import requests

from common.configuration_manager_consumer import RequestConfigurationManager
from common.const import ErrMsg, ExitCode
from common.exceptions import PluginProcessException
from common.policy_manager_consumer import RequestPolicyManager
from common.request_params_enum import RequestParams


class LayoutDesignMgr:
    """Function Execution Class"""

    def __init__(self, configs: object, logger: object) -> None:
        """Constructor

        Args:
            configs (object): Configuration file content data.
                              References the IP address and port number of
                              the constraint management function and design architecture.
            logger (object): Logger library object
        """
        self.policy_manager_uri = configs.policy_manager_configs["uri"]
        self.policy_manager_timeout = configs.policy_manager_configs["timeout"]

        self.configuration_manager_uri = configs.configuration_manager_configs["uri"]
        self.configuration_manager_timeout = configs.configuration_manager_configs["timeout"]

        self.logger = logger
        self.server_connection_conf_interval = configs.server_connection_configs["interval"]
        self.server_connection_conf_max_count = configs.server_connection_configs["max_count"]

        self.resp_dict_nodes_info = None

    def _key_check(self, query_params: dict, key: str):
        if key in query_params:
            return query_params[key]
        else:
            return None

    def get_design(
        self,
        plugin: object,
        design_engine: str,
        design_id: str = None,
        query_params: dict = {},
    ) -> object:
        """A method that executes design result retrieval from the design engine and returns the results

        Args:
            plugin (object): loaded plugin object
            design_engine (str): design engine name
            design_id (str): design ID. If this parameter is None, get all design.
            query_params (dict): query params. fields, limit, offset, sort_by, order_by, status.

        Returns:
            dict: Return the command return value, status code, error code, error message, and design results.
        """
        logger = self.logger
        resp_dict = {
            "return_value": 0,
            "status_code": HTTPStatus.OK.value,
            "error_code": "",
            "error_message": "",
            "result": {},
        }
        try:
            if design_id is not None:
                resp = plugin.get_design(design_engine, design_id)
            else:
                resp = plugin.get_all_design(
                    design_engine,
                    self._key_check(query_params, "fields"),
                    self._key_check(query_params, "limit"),
                    self._key_check(query_params, "offset"),
                    self._key_check(query_params, "sort_by"),
                    self._key_check(query_params, "order_by"),
                    self._key_check(query_params, "status"),
                )
            logger.info(f"Request completed. design_engine: {design_engine}")
            logger.debug_body(f"Request completed. design_engine: {design_engine}, response content: {resp}")
            self._set_resp_dict_get(resp, resp_dict)
        except PluginProcessException as err:
            self._set_resp_dict_for_pluginprocesserror(resp_dict, err, logger, design_engine)
        except Exception as err:  # pylint: disable=W0703
            self._set_resp_dict_for_pluginothererror(resp_dict, err, logger, design_engine)
        return resp_dict

    def _get_policy(self):
        """Get all effective policies from policy manager.

        Returns:
            dict: Dictionary data containing the obtained policies.
        """
        logger = self.logger
        request_policy = RequestPolicyManager(
            logger,
            self.policy_manager_uri,
            self.policy_manager_timeout,
            self.server_connection_conf_interval,
            self.server_connection_conf_max_count,
        )
        resp_dict = {
            "return_value": 0,
            "status_code": HTTPStatus.OK.value,
            "error_code": "",
            "error_message": "",
            "designID": "",
            "result": {},
        }

        try:
            resp_policy = request_policy.get_all_enabled_policy()
            logger.info(f"Request completed. status:[{resp_policy.status_code}]")
            self._set_resp_dict_get_policy(resp=resp_policy, resp_dict=resp_dict, logger=logger)
        except requests.ConnectionError as err:
            resp_dict["return_value"] = ExitCode.CONNECTION_ERR
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["error_code"] = "E20005"
            resp_dict["error_message"] = ErrMsg.E20005.format(self.policy_manager_uri + "/policies")
            logger.error(
                resp_dict["error_message"],
                stack_info=False,
            )
            logger.error(
                str(err),
                stack_info=False,
            )
            return resp_dict
        except Exception as err:  # pylint: disable=W0703
            resp_dict["return_value"] = ExitCode.INTERNAL_ERR
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["error_code"] = "E20006"
            resp_dict["error_message"] = ErrMsg.E20006
            logger.error(
                f"E20006: {ErrMsg.E20006_detail.format(str(err))}",
                stack_info=False,
            )
            return resp_dict

        return resp_dict

    def _get_nodes_info(self):
        """Get the node information.

        Returns:
            resp_dict: Dictionary data containing the obtained nodo information.
        """
        logger = self.logger
        request_configuration = RequestConfigurationManager(
            logger,
            self.configuration_manager_uri,
            self.configuration_manager_timeout,
            self.server_connection_conf_interval,
            self.server_connection_conf_max_count,
        )
        resp_dict = {
            "return_value": 0,
            "status_code": HTTPStatus.OK.value,
            "error_code": "",
            "error_message": "",
            "designID": "",
            "nodes_info": [],
        }

        try:
            resp_nodes_info = request_configuration.get_nodes()
            logger.info(f"Request completed. status:[{resp_nodes_info.status_code}]")
            self._set_resp_dict_get_nodes_info(resp=resp_nodes_info, resp_dict=resp_dict, logger=logger)
        except requests.ConnectionError as err:
            resp_dict["return_value"] = ExitCode.CONNECTION_ERR
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["error_code"] = "E20005"
            resp_dict["error_message"] = ErrMsg.E20005.format(self.configuration_manager_uri + "/nodes")
            logger.error(
                resp_dict["error_message"],
                stack_info=False,
            )
            logger.error(
                str(err),
                stack_info=False,
            )
            return resp_dict
        except Exception as err:  # pylint: disable=W0703
            resp_dict["return_value"] = ExitCode.INTERNAL_ERR
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["error_code"] = "E20006"
            resp_dict["error_message"] = ErrMsg.E20006
            logger.error(
                f"E20006: {ErrMsg.E20006_detail.format(str(err))}",
                stack_info=False,
            )
            return resp_dict

        return resp_dict

    def _get_resources_info(self, resource_group_id: list = None):
        """Get the resource information.

        Returns:
            resp_dict: Dictionary data containing the obtained resource information
        """
        logger = self.logger
        request_configuration = RequestConfigurationManager(
            logger,
            self.configuration_manager_uri,
            self.configuration_manager_timeout,
            self.server_connection_conf_interval,
            self.server_connection_conf_max_count,
        )
        resp_dict = {
            "return_value": 0,
            "status_code": HTTPStatus.OK.value,
            "error_code": "",
            "error_message": "",
            "designID": "",
            "resources_info": [],
        }

        try:
            resp_resources_info = request_configuration.get_resources(resource_group_id)
            logger.info(f"Request completed. status:[{resp_resources_info.status_code}]")
            self._set_resp_dict_get_resources_info(resp=resp_resources_info, resp_dict=resp_dict, logger=logger)
        except requests.ConnectionError as err:  # pragma: no cover
            resp_dict["return_value"] = ExitCode.CONNECTION_ERR
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["error_code"] = "E20005"
            resp_dict["error_message"] = ErrMsg.E20005.format(self.configuration_manager_uri)
            logger.error(
                resp_dict["error_message"],
                stack_info=False,
            )
            logger.error(
                str(err),
                stack_info=False,
            )
            return resp_dict
        except Exception as err:  # pylint: disable=W0703
            resp_dict["return_value"] = ExitCode.INTERNAL_ERR
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["error_code"] = "E20006"
            resp_dict["error_message"] = ErrMsg.E20006
            logger.error(
                f"E20006: {ErrMsg.E20006_detail.format(str(err))}",
                stack_info=False,
            )
            return resp_dict

        return resp_dict

    def request_design(
        self,
        plugin: dict,
        request_resource: list,
        colocate_groups: dict,
        service_list: list,
        target_service_list: list,
        request_id: str,
        design_engine: str,
        resource_group_id: list = None,
        no_condition: bool = False,
        partial_design: bool = True,
    ):
        """Request design for the target design engine

        Args:
            plugin (dict): Pluginfile.
            request_resource (list): Service request resources information.
            colocate_groups (dict): Colocate groups information.
            service_list (list): Services information.
            target_service_list (list): Target services information.
            request_id (string): Request ID.
            design_engine (string, optional): Design engine name. Defaults to value written to the configuration file.
            resource_group_id (list, optional): Resource Group ID. Defaults to None.
            no_condition (bool, optional): Flag whether to skip creating transition conditions. Defaults to false.
            partial_design (bool, optional): Flag whether it is a partial design. Defaults to True.

        Returns:
            resp_dict (dict):  Response returned by the design engine.
        """
        logger = self.logger
        data = {}
        request_params = plugin.get_request_params(design_engine)

        resp_dict = {
            "return_value": 0,
            "status_code": HTTPStatus.ACCEPTED.value,
            "error_code": "",
            "error_message": "",
            "designID": "",
        }

        # Get policies
        if RequestParams.POLICIES in request_params:
            resp_dict_policy = self._get_policy()
            if resp_dict_policy["return_value"] != 0:
                return resp_dict_policy

            try:
                policies = self._create_policies_from_result(resp_dict_policy["result"])
                data["policies"] = policies
            except Exception as err:  # pylint: disable=W0703
                resp_dict["return_value"] = ExitCode.INTERNAL_ERR
                resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
                resp_dict["error_code"] = "E20006"
                resp_dict["error_message"] = ErrMsg.E20006_detail.format(str(err))
                logger.error(f'{resp_dict["error_code"]}: {ErrMsg.E20006_detail.format(str(err))}')
                return resp_dict

        # Get nodes
        if RequestParams.NODES in request_params:
            self.resp_dict_nodes_info = self._get_nodes_info()
            if self.resp_dict_nodes_info["return_value"] != 0:
                return self.resp_dict_nodes_info

            data["nodes"] = self.resp_dict_nodes_info["nodes_info"]

        # Set service request resources
        if RequestParams.RESOURCES in request_params:
            resp_dict_resources_info = self._get_resources_info(resource_group_id)
            if resp_dict_resources_info["return_value"] != 0:
                return resp_dict_resources_info

            data["resources"] = resp_dict_resources_info["resources_info"]

        # Set flags
        if RequestParams.OPTION_FLAGS in request_params:
            data["noCondition"] = no_condition
            data["partialDesign"] = partial_design
            data["designAllNodes"] = not partial_design

        # Set service request resources
        if RequestParams.SERVICE_SET_REQUEST_RESOURCES in request_params:
            data["serviceSetRequestResources"] = request_resource
            data["colocateGroups"] = colocate_groups

        # Set services
        if RequestParams.SERVICES in request_params:
            data["services"] = []
            if partial_design is True and target_service_list:
                data["services"] = target_service_list
            elif partial_design is False and service_list:
                data["services"] = service_list

        # Make target Node IDs
        if RequestParams.TARGET_NODE_IDS in request_params:
            redesign_node = []
            if partial_design is True:
                redesign_node = self._extract_redesign_node(service_list, target_service_list)
            data["targetNodeIDs"] = redesign_node

        # Set request ID
        if RequestParams.REQUEST_ID in request_params:
            data["requestID"] = request_id

        try:
            resp_engine = plugin.request_design(design_engine, data)
            logger.info(f"Request completed. request_id: {request_id}, design ID: {resp_engine}")
            logger.info_body(
                f"Request completed. request_id: {request_id}, design ID: {resp_engine},"
                f" request_data: {json.dumps(data)}"
            )
            self._set_resp_dict_post(resp=resp_engine, resp_dict=resp_dict)
        except PluginProcessException as err:
            # The destination of the configured design engine was incorrect.
            logger.error(f"Request failed. request_id: {request_id}", stack_info=False)
            logger.error_body(
                f"Request failed. request_id: {request_id}, request_data: {json.dumps(data)}",
                stack_info=False,
            )
            self._set_resp_dict_for_pluginprocesserror(resp_dict, err, logger, design_engine)
        except Exception as err:  # pylint: disable=W0703
            # Additionally, an internal server error occurred.
            logger.error(f"Request failed. request_id: {request_id}", stack_info=False)
            logger.error_body(
                f"Request failed. request_id: {request_id}, request_data: {json.dumps(data)}",
                stack_info=False,
            )
            self._set_resp_dict_for_pluginothererror(resp_dict, err, logger, design_engine)
        return resp_dict

    def put_design(self, plugin: object, design_engine: str, design_id: str):
        """A function to execute the PUT method for the design engine.

        Args:
            plugin (object): loaded plugin object
            design_engine (str): design engine name
            design_id (str): designID

        Returns:
            resp_dict: Return the command return value, status code, error code, error message, and design results.
        """
        logger = self.logger
        resp_dict = {
            "return_value": 0,
            "status_code": HTTPStatus.ACCEPTED.value,
            "result": {},
            "error_code": "",
            "error_message": "",
            "status": "",  # Insert the value only if return_value is 0
        }
        try:
            resp = plugin.cancel_design(design_engine, design_id)
            logger.info(f"Request completed. status:[{resp}]")
            self._set_resp_dict_put(resp=resp, resp_dict=resp_dict)
        except PluginProcessException as err:
            self._set_resp_dict_for_pluginprocesserror(resp_dict, err, logger, design_engine)
        except Exception as err:  # pylint: disable=W0703
            self._set_resp_dict_for_pluginothererror(resp_dict, err, logger, design_engine)

        return resp_dict

    def delete_design(self, plugin: object, design_engine: str, design_id: str) -> object:
        """A method to delete design results from the design engine and return the result.

        Args:
            plugin (object): loaded plugin object
            design_engine (str): design engine name
            design_id (str): designID

        Returns:
            dict: Return the command return value, status code, error code, error message, and design results.
        """
        logger = self.logger
        resp_dict = {
            "return_value": 0,
            "status_code": HTTPStatus.NO_CONTENT.value,
            "error_code": "",
            "error_message": "",
        }
        try:
            plugin.delete_design(design_engine, design_id)
            logger.info("Request completed.")
            self._set_resp_dict_delete(resp_dict)
        except PluginProcessException as err:
            self._set_resp_dict_for_pluginprocesserror(resp_dict, err, logger, design_engine)
        except Exception as err:  # pylint: disable=W0703
            self._set_resp_dict_for_pluginothererror(resp_dict, err, logger, design_engine)

        return resp_dict

    def _extract_service_node(self, services: list):
        """A function to extract node from services.

        Args:
            services (list): service list

        Returns:
            list: service node
        """
        service_set = set()

        if services is not None:
            for service_info in services:
                instances = service_info.get("instances", [])
                for instance_info in instances:
                    node_id = instance_info.get("nodeID", 0)
                    if node_id != 0:
                        service_set.add(node_id)

        service_node = list(service_set)

        return service_node

    def _extract_redesign_node(self, service_list: list, target_service_list: list):
        """A function to extract redesign node id list from service list and
        target service list when partial design is specified.

        Args:
            service_list (list): service list
            target_service_list (list): target service list

        Returns:
            list: node id list
        """

        target_service_node = self._extract_service_node(target_service_list)
        service_node = self._extract_service_node(service_list)
        node_id_set = set()
        if self.resp_dict_nodes_info is not None and "nodes_info" in self.resp_dict_nodes_info:
            for node in self.resp_dict_nodes_info["nodes_info"]:
                if "id" in node:
                    node_id_set.add(node["id"])

        for node_id in service_node:
            node_id_set.discard(node_id)

        node_id_set.update(target_service_node)
        node_id_list = list(node_id_set)

        return node_id_list

    def _create_policies_from_result(self, resp_policy_content: dict):
        """A function to convert the policies obtained from policy manager to match the interface of the design engine.

        Args:
            resp_policy_content (dict): The obtained policy.

        Returns:
            dict: Transformed policies.
        """
        policies = {}

        if "policies" not in resp_policy_content:
            msg = "Invalid response from Policy Manager. Not exist key: policies."
            raise Exception(msg)

        for policy in resp_policy_content["policies"]:
            if "category" not in policy:
                msg = "Invalid response from Policy Manager. Not exist key: category."
                raise Exception(msg)
            category_name = policy["category"]
            if category_name not in policies:
                policies[category_name] = {}
            if "policy" not in policy:
                msg = "Invalid response from Policy Manager. Not exist key: policy."
                raise Exception(msg)
            for key in policy["policy"].keys():
                if key not in policies[category_name]:
                    policies[category_name][key] = {}
                for device_type in policy["policy"][key].keys():
                    policies[category_name][key][device_type] = policy["policy"][key][device_type]

        return policies

    def _set_resp_dict_get(self, resp: object, resp_dict: object):
        """Creation of return data for obtaining design results

        Args:
            resp (object): Response data
            resp_dict (object): Return data object
        """
        resp_dict["status_code"] = HTTPStatus.OK.value
        resp_dict["result"] = resp

    def _set_error_message_component_error(self, resp: object, resp_dict: object, component_name: str, logger: object):
        """Handling of returned errors from components using a REST API

        Args:
            resp (object): Response data
            resp_dict (object): Return data object
            component_name (string): Component name
            logger (object): Logger library object

        """
        resp_dict["return_value"] = ExitCode.OTHER_ERR
        resp_dict["error_code"] = "E20003"
        if "application/json" in resp.headers["Content-Type"]:
            resp_content = resp.json()
            if "message" in resp_content:
                resp_dict["error_message"] = ErrMsg.E20003.format(component_name) + " " + resp_content["message"]
                logger.error(
                    f'{ErrMsg.E20003.format(component_name)} {resp_content["message"]}',
                    stack_info=False,
                )
            else:
                resp_dict["error_message"] = ErrMsg.E20003.format(component_name)
                logger.error(
                    f"{ErrMsg.E20003.format(component_name)} Message is null.",
                    stack_info=False,
                )
        else:
            resp_dict["error_message"] = ErrMsg.E20003.format(component_name)
            logger.error(ErrMsg.E20003.format(component_name), stack_info=False)

    def _set_resp_dict_get_policy(self, resp: object, resp_dict: object, logger: object):
        """Creation of return data for retrieving policies

        Args:
            resp (object): Response data
            resp_dict (object): Return data object
            logger (object): Logger library object
        """
        resp_dict["status_code"] = resp.status_code
        if resp.status_code == HTTPStatus.OK.value:
            resp_dict["result"] = resp.json()
        elif resp.status_code in [
            HTTPStatus.BAD_REQUEST.value,
            HTTPStatus.INTERNAL_SERVER_ERROR.value,
        ]:
            self._set_error_message_component_error(resp, resp_dict, "Policy Manager", logger)
        else:
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["return_value"] = ExitCode.OTHER_ERR
            resp_dict["error_code"] = "E20003"
            resp_dict["error_message"] = ErrMsg.E20003.format("Policy Manager")
            logger.error(
                f'E20003: {ErrMsg.E20003.format("Policy Manager")} ' f"Status code: {str(resp.status_code)}",
                stack_info=False,
            )

    def _set_error_message_not_exist_key(self, resp_dict: object, component_name: str, key_name: str, logger: object):
        """Set error information when the key does not exist

        Args:
            resp_dict (object): Return data object
            component_name (string): Component name
            key_name (string): Key name
            logger (object): Logger library object
        """
        resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
        resp_dict["return_value"] = ExitCode.INTERNAL_ERR
        resp_dict["error_code"] = "E20006"
        resp_dict["error_message"] = ErrMsg.E20006_detail.format(
            "Invalid response from " + component_name + ". Not exist key: " + key_name + "."
        )
        logger.error(
            f'{resp_dict["error_code"]}: {resp_dict["error_message"]}',
            stack_info=False,
        )

    def _set_error_resources_not_exist(self, resp_dict: object, logger: object):
        """Set error information when resource information does not exist

        Args:
            resp_dict (object): Return data object
            logger (object): Logger library object
        """
        resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
        resp_dict["return_value"] = ExitCode.NO_RESOURCES_ERR
        resp_dict["error_code"] = "E20007"
        resp_dict["error_message"] = ErrMsg.E20007
        logger.error(
            f'{resp_dict["error_code"]}: {resp_dict["error_message"]}',
            stack_info=False,
        )

    def _set_resp_dict_get_nodes_info(self, resp: object, resp_dict: object, logger: object):
        """Creation of return data for node information retrieval

        Args:
            resp (object): Response data
            resp_dict (object): Return data object
            logger (object): Logger library object
        """
        resp_dict["status_code"] = resp.status_code
        if resp.status_code == HTTPStatus.OK.value:
            resp_nodes_info_content = resp.json()
            if "nodes" in resp_nodes_info_content:
                resp_dict["nodes_info"] = resp_nodes_info_content["nodes"]
            else:
                self._set_error_message_not_exist_key(resp_dict, "Configuration Manager", "nodes", logger)
        elif resp.status_code == HTTPStatus.INTERNAL_SERVER_ERROR.value:
            self._set_error_message_component_error(resp, resp_dict, "Configuration Manager", logger)
        else:
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["return_value"] = ExitCode.OTHER_ERR
            resp_dict["error_code"] = "E20003"
            resp_dict["error_message"] = ErrMsg.E20003.format("Configuration Manager")
            logger.error(
                f'E20003: {ErrMsg.E20003.format("Configuration Manager")} ' f"Status code: {str(resp.status_code)}",
                stack_info=False,
            )

    def _set_resp_dict_get_resources_info(self, resp: object, resp_dict: object, logger: object):
        """Creation of return data for resource information retrieval

        Args:
            resp (object): Response data
            resp_dict (object): Return data object
            logger (object): Logger library object
        """
        resp_dict["status_code"] = resp.status_code
        if resp.status_code == HTTPStatus.OK.value:
            resp_resources_info_content = resp.json()
            if "count" in resp_resources_info_content:
                if resp_resources_info_content["count"] == 0:
                    self._set_error_resources_not_exist(resp_dict, logger)
                    return
            else:
                self._set_error_message_not_exist_key(resp_dict, "Configuration Manager", "count", logger)
                return
            if "resources" in resp_resources_info_content:
                resp_dict["resources_info"] = resp_resources_info_content["resources"]
                return
            else:
                self._set_error_message_not_exist_key(resp_dict, "Configuration Manager", "resources", logger)
                return
        elif resp.status_code == HTTPStatus.INTERNAL_SERVER_ERROR.value:
            self._set_error_message_component_error(resp, resp_dict, "Configuration Manager", logger)
            return
        else:
            resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
            resp_dict["return_value"] = ExitCode.OTHER_ERR
            resp_dict["error_code"] = "E20003"
            resp_dict["error_message"] = ErrMsg.E20003.format("Configuration Manager")
            logger.error(
                f'E20003: {ErrMsg.E20003.format("Configuration Manager")} ' f"Status code: {str(resp.status_code)}",
                stack_info=False,
            )

    def _set_resp_dict_post(self, resp: object, resp_dict: object):
        """Creation of return data for layout design request

        Args:
            resp (object): Response data
            resp_dict (object): Return data object
        """
        resp_dict["status_code"] = HTTPStatus.ACCEPTED.value
        resp_dict["designID"] = resp

    def _set_resp_dict_put(self, resp: object, resp_dict: object):
        """Creation of return data for layout design cancel

        Args:
            resp (object): Response data
            resp_dict (object): Return data object
        """
        resp_dict["result"] = {"status": resp}
        resp_dict["status"] = resp
        if resp == "CANCELING":
            resp_dict["status_code"] = HTTPStatus.ACCEPTED.value
        else:
            resp_dict["status_code"] = HTTPStatus.OK.value

    def _set_resp_dict_delete(self, resp_dict: object):
        """Creation of return data for design result deletion

        Args:
            resp_dict (object): Return data object
        """
        resp_dict["status_code"] = HTTPStatus.NO_CONTENT.value

    def _set_resp_dict_for_pluginprocesserror(self, resp_dict: object, err: object, logger: object, design_engine: str):
        """Creation of return data for PluginProcessException

        Args:
            resp_dict (object): Return data object
            err (object): Error object
            logger (object): Logger library object
            design_engine(string): Design engine
        """
        resp_dict["return_value"] = ExitCode.PLUGIN_ERR
        resp_dict["status_code"] = err.status_code
        resp_dict["error_code"] = "E20009"
        resp_dict["error_message"] = ErrMsg.E20009.format(design_engine) + " " + str(err)
        logger.error(
            resp_dict["error_message"],
            stack_info=False,
        )
        logger.error(
            str(err),
            stack_info=False,
        )

    def _set_resp_dict_for_pluginothererror(self, resp_dict: object, err: object, logger: object, design_engine: str):
        """Creation of return data when an exception occurs in a plugin file

        Args:
            resp_dict (object): Return data object
            err (object): Error object
            logger (object): Logger library object
            design_engine(string): Design engine
        """
        resp_dict["return_value"] = ExitCode.PLUGIN_ERR
        resp_dict["status_code"] = HTTPStatus.INTERNAL_SERVER_ERROR.value
        resp_dict["error_code"] = "E20009"
        resp_dict["error_message"] = ErrMsg.E20009.format(design_engine)
        logger.error(
            resp_dict["error_message"],
            stack_info=False,
        )
        logger.error(
            str(err),
            stack_info=False,
        )
