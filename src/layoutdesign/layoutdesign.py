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
"""Layout design command
Command processing for layout design
"""

import json
import os
import sys
from typing import Optional

from jsonschema import validate

from common import cli
from common.base import BaseDesignEnginePlugin
from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.const import (
    LAYOUT_DESIGN_CONFIG_FILE,
    LIMIT_DEFAULT,
    LIMIT_MIN,
    LOG_CONFIG_FILE,
    OFFSET_DEFAULT,
    OFFSET_MIN,
    OPTION_NAME_FIELDS,
    OPTION_NAME_LIMIT,
    OPTION_NAME_OFFSET,
    OPTION_NAME_ORDER_BY,
    OPTION_NAME_SORT_BY,
    OPTION_NAME_STATUS,
    ORDER_BY_DEFAULT,
    PACKAGE_NAME,
    SORT_BY_DEFAULT,
    ErrMsg,
    ExitCode,
)
from common.exceptions import PluginProcessException
from common.layoutdesign_mgr import LayoutDesignMgr
from common.logger import Logger
from common.plugin import Plugin
from common.schemas.colocateGroups_schema import colocateGroups as colocateGroups_schema
from common.schemas.fields_schema import fields as fields_schema
from common.schemas.resourceGroupIDs_schema import resourceGroupIDs as resourceGroupIDs_schema
from common.schemas.services_schema import services as services_schema
from common.schemas.serviceSetRequestResources_schema import (
    serviceSetRequestResources as serviceSetRequestResources_schema,
)
from common.schemas.sort_schema import order_by as order_by_schema
from common.schemas.sort_schema import sort_by as sort_by_schema
from common.schemas.status_schema import status as status_schema


def _split_comma_delimited(target: str) -> list:
    """Convert to a list using commas as separators

    Args:
        target (str): Target string for conversion

    Returns:
        list: Resulting list
    """
    # Convert the target's comma-separated information into a list
    if target is None:
        return None
    resp_list = []
    # When the target is neither None nor an empty string
    # Replace , with spaces, then convert to a list using spaces as separators
    resp_list = target.replace(",", " ").split()
    return resp_list


def _get_argument_file(arg_file: str, arg_name: str, logger: Logger) -> dict:
    """Retrieve information from the file specified by the argument

    Args:
        arg_file (str): File name
        arg_name (str): Argument name
        logger (Logger): Log output object

    Returns:
        dict: Information in the file
    """
    file_info = {}
    try:
        with open(arg_file, mode="r", encoding="utf-8") as file:
            file_info = json.load(file)
    except FileNotFoundError as err:
        logger.error(f"E20001: Specified file not found: {arg_name}.", stack_info=False)
        logger.error(str(err))
        print(f"E20001: Specified file not found: {arg_name}.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)
    except json.JSONDecodeError as err:
        logger.error(f"E20002: {ErrMsg.E20002_NOT_JSON.format(arg_name)}", stack_info=False)
        logger.error(str(err))
        print(f"E20002: {ErrMsg.E20002_NOT_JSON.format(arg_name)}", file=sys.stderr)
        sys.exit(ExitCode.JSON_FORMAT_ERR)
    except Exception as err:  # pylint: disable=W0703
        # This error case may not be necessary, but it's included just in case.
        logger.error(f"E20002: {ErrMsg.E20002.format(arg_name)}", stack_info=False)
        logger.error(str(err))
        print(f"E20002: {ErrMsg.E20002.format(arg_name)}", file=sys.stderr)
        sys.exit(ExitCode.JSON_FORMAT_ERR)
    return file_info


def _check_int_value(
    value: Optional[int],
    min_value: int,
    default_value: int,
    option_name: str,
    logger: Logger,
) -> int:
    """Validation check for int-type parameter

    Args:
        value (Optional[int]): Value of an int-type argument
        min_value (int): Minimum value
        default_value (int): Default value
        option_name (str): Argument name
        logger (Logger): Log output object

    Returns:
        int: Value after checking (returning the default value if no value is specified)
    """
    if value is None:
        return default_value
    elif value < min_value:
        logger.error(
            f"E20001: Invalid value is specified: {option_name}.",
            stack_info=False,
        )
        print(f"E20001: Invalid value is specified: {option_name}.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)
    return value


def _check_str_value(
    value: Optional[str],
    schema: dict,
    default_value: str,
    option_name: str,
    logger: Logger,
) -> str:
    """Validation check for str-type parameter

    Args:
        value (Optional[str]): Value of an str-type argument
        schema (dict): Schema definition
        default_value (str): Default value
        option_name (str): Argument name
        logger (Logger): Log output object

    Returns:
        str: String after checking (returning the default value if no value is specified)
    """
    if value is None:
        return default_value
    try:
        validate(value, schema)
    except Exception as err:
        logger.error(
            f"E20001: Invalid value is specified: {option_name}.",
            stack_info=False,
        )
        logger.error(str(err))
        print(
            f"E20001: Invalid value is specified: {option_name}.",
            file=sys.stderr,
        )
        sys.exit(ExitCode.ARGUMENT_ERR)
    return value


def _command_req(arg: object, configs: ConfigLoader, logger: Logger) -> None:
    """Layout design request handler function

    Args:
        arg (object): Argument information at command execution
        configs (ConfigLoader): Configuration file information
        logger (Logger): Log output object
    """
    logger.info(
        f"_command_req() is called. request_resource: {arg.request_resource}, "
        f"service_list: {arg.service_list}, target_service_list: {arg.target_service_list}, "
        f"resource_group_id: {arg.resource_group_id}, design_engine: {arg.design_engine}, "
        f"no_condition: {arg.no_condition}, overall_design: {arg.overall_design}"
    )

    # services info get
    service_list = []
    if arg.service_list is not None:
        service_list = _get_argument_file(arg.service_list, "--service-list", logger)

    # target services info get
    target_service_list = []
    if arg.target_service_list is not None:
        target_service_list = _get_argument_file(arg.target_service_list, "--target-service-list", logger)

    # service set request resources get
    request_resource = {}
    if arg.request_resource is not None:
        request_resource = _get_argument_file(arg.request_resource, "--request-resource", logger)
    else:
        request_resource["serviceSetRequestResources"] = []
        request_resource["colocateGroups"] = {}
        request_resource["requestID"] = ""

    # input data validate
    try:
        validate(service_list, services_schema)
    except Exception as err:
        logger.error("E20001: Invalid value is specified for services.", stack_info=False)
        logger.error(str(err))
        print("E20001: Invalid value is specified for services.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)

    try:
        validate(target_service_list, services_schema)
    except Exception as err:
        logger.error("E20001: Invalid value is specified for targetServices.", stack_info=False)
        logger.error(str(err))
        print("E20001: Invalid value is specified for targetServices.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)

    if "serviceSetRequestResources" not in request_resource:
        request_resource["serviceSetRequestResources"] = []
    try:
        validate(request_resource["serviceSetRequestResources"], serviceSetRequestResources_schema)
    except Exception as err:
        logger.error(
            "E20001: Invalid value is specified for serviceSetRequestResources.",
            stack_info=False,
        )
        logger.error(str(err))
        print(
            "E20001: Invalid value is specified for serviceSetRequestResources.",
            file=sys.stderr,
        )
        sys.exit(ExitCode.ARGUMENT_ERR)

    if "colocateGroups" not in request_resource:
        request_resource["colocateGroups"] = {}
    try:
        validate(request_resource["colocateGroups"], colocateGroups_schema)
    except Exception as err:
        logger.error(
            "E20001: Invalid value is specified for colocateGroups.",
            stack_info=False,
        )
        logger.error(str(err))
        print(
            "E20001: Invalid value is specified for colocateGroups.",
            file=sys.stderr,
        )
        sys.exit(ExitCode.ARGUMENT_ERR)

    if "requestID" not in request_resource:
        request_resource["requestID"] = ""
    if type(request_resource["requestID"]) is not str:
        logger.error(
            "E20001: Invalid value is specified for requestID.",
            stack_info=False,
        )
        print(
            "E20001: Invalid value is specified for requestID.",
            file=sys.stderr,
        )
        sys.exit(ExitCode.ARGUMENT_ERR)

    # Format resource group IDs into a list.
    rgid_list = _split_comma_delimited(arg.resource_group_id)

    try:
        if rgid_list is not None:
            validate(rgid_list, resourceGroupIDs_schema)
    except Exception as err:
        logger.error(
            "E20001: Invalid value is specified: --resource-group-id.",
            stack_info=False,
        )
        logger.error(str(err))
        print(
            "E20001: Invalid value is specified: --resource-group-id.",
            file=sys.stderr,
        )
        sys.exit(ExitCode.ARGUMENT_ERR)

    # Convert overallDesign to partialDesign.
    partial_design = not arg.overall_design

    design_engine = _check_design_engine(configs, arg.design_engine)

    _check_design_engine_in_plugin(plugin, logger, design_engine)

    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.request_design(
        plugin,
        request_resource["serviceSetRequestResources"],
        request_resource["colocateGroups"],
        service_list,
        target_service_list,
        request_resource["requestID"],
        design_engine,
        rgid_list,
        arg.no_condition,
        partial_design,
    )
    # Example of resp_dict
    # resp_dict = {
    #    "return_value": 0,
    #    "status_code": 200,
    #    "error_code": "error_code_data",
    #    "error_message": "error_message_data",
    #    "designID": "xxxxxxxxx",
    # }

    if resp_dict["return_value"] == ExitCode.NORMAL:
        logger.info(f'Request was successful. Start designing. designID = {resp_dict["designID"]}')
        print("Request was successful. Start designing.")
        print(f'designID = {resp_dict["designID"]}')
    else:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        print(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', file=sys.stderr)

    sys.exit(resp_dict["return_value"])


def _check_design_engine(configs: object, arg: object):
    """check design engine parameter

    Args:
        configs (ConfigLoader): Configuration file information
        arg (object): Argument information at command execution
    """
    if arg is None:
        design_engine = configs.plugin_configs["default"]
    else:
        design_engine = arg
    return design_engine


def _check_design_engine_in_plugin(plugin: object, logger: object, design_engine: str):
    """check design engine in plugin parameter

    Args:
        plugin (object): plugin loader
        logger (Logger): Log output object
        design_engine (str): design engine parameter value
    """
    if design_engine not in plugin.get_design_engines():
        message = "The specified design engine does not exist."
        logger.error(f"E20001: {message}", stack_info=False)
        print(f"E20001: {message}", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)


def _command_get(arg: object, configs: ConfigLoader, logger: Logger) -> None:
    """Handler function for obtaining layout design results

    Args:
        arg (object): Argument information at command execution
        configs (ConfigLoader): Configuration file information
        logger (Logger): Log output object
    """
    query_params = dict()
    logger.info(
        f"_command_get() is called. design_engine: {arg.design_engine}, design_id: {arg.design_id}, "
        f"fields: {arg.fields}, limit: {arg.limit}, offset: {arg.offset}, "
        f"sort_by: {arg.sort_by}, order_by: {arg.order_by}, status: {arg.status}"
    )
    fields_list = _split_comma_delimited(arg.fields)
    status_list = _split_comma_delimited(arg.status)

    if arg.design_id is not None and arg.design_id == "":
        logger.error(
            "E20001: Invalid value is specified: --design-id.",
            stack_info=False,
        )
        print("E20001: Invalid value is specified: --design-id.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)

    query_params["fields"] = _check_str_value(fields_list, fields_schema, None, OPTION_NAME_FIELDS, logger)

    query_params["limit"] = _check_int_value(arg.limit, LIMIT_MIN, LIMIT_DEFAULT, OPTION_NAME_LIMIT, logger)

    query_params["offset"] = _check_int_value(arg.offset, OFFSET_MIN, OFFSET_DEFAULT, OPTION_NAME_OFFSET, logger)

    query_params["sort_by"] = _check_str_value(
        arg.sort_by, sort_by_schema, SORT_BY_DEFAULT, OPTION_NAME_SORT_BY, logger
    )

    query_params["order_by"] = _check_str_value(
        arg.order_by,
        order_by_schema,
        ORDER_BY_DEFAULT,
        OPTION_NAME_ORDER_BY,
        logger,
    )

    query_params["status"] = _check_str_value(status_list, status_schema, None, OPTION_NAME_STATUS, logger)

    if arg.output and (arg.output.endswith(os.sep) or os.path.isdir(arg.output)):
        logger.error(
            "E20001: Output path points to a directory.",
            stack_info=False,
        )
        print("E20001: Output path points to a directory.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)

    design_engine = _check_design_engine(configs=configs, arg=arg.design_engine)

    _check_design_engine_in_plugin(plugin, logger, design_engine)

    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.get_design(plugin, design_engine, arg.design_id, query_params)
    # Example of resp_dict
    #    resp_dict = {
    #        "return_value": 0,
    #        "status_code": 200,
    #        "error_code": "error_code_data",
    #        "error_message": "error_message_data",
    #        "result": {"data": "BBB", "data2": "CCC"},
    #    }

    if resp_dict["return_value"] == ExitCode.NORMAL:
        result_data = resp_dict["result"]
        if arg.design_id is not None:
            result_data["designID"] = arg.design_id
        if arg.output is None:
            print(json.dumps(result_data, indent=4))
        else:
            # Write to a file
            path = arg.output
            try:
                with open(file=path, mode="w", encoding="utf-8") as file:
                    json.dump(result_data, file, indent=4)
                print("Success.")
            except Exception as err:  # pylint: disable=W0703
                logger.error(f"E20006: {ErrMsg.E20006}", stack_info=False)
                logger.error(str(err))
                print(f"E20006: {ErrMsg.E20006}", file=sys.stderr)
                sys.exit(ExitCode.INTERNAL_ERR)
        # Log output on successful completion
        logger.info(f"_command_get() is successful. designID = {arg.design_id}")
        logger.debug_body(f"_command_get() is successful. designID = {arg.design_id}, result_data: {result_data}")
    else:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        print(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', file=sys.stderr)

    sys.exit(resp_dict["return_value"])


def _command_cancel(arg: object, configs: ConfigLoader, logger: Logger) -> None:
    """Handler function for layout design cancellation

    Args:
        arg (object): Argument information at command execution
        configs (ConfigLoader): Configuration file information
        logger (Logger): Log output object
    """
    logger.info(f"_command_cancel() is called. design_engine: {arg.design_engine}, design_id: {arg.design_id}")

    if arg.design_id is not None and arg.design_id == "":
        logger.error(
            "E20001: Invalid value is specified: --design-id.",
            stack_info=False,
        )
        print("E20001: Invalid value is specified: --design-id.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)

    design_engine = _check_design_engine(configs=configs, arg=arg.design_engine)

    _check_design_engine_in_plugin(plugin, logger, design_engine)

    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.put_design(plugin, design_engine, arg.design_id)
    # Example of resp_dict
    #    resp_dict = {
    #        "return_value": 0,
    #        "status_code": 200,
    #        "error_code": "error_code_data",
    #        "error_message": "error_message_data",
    #        "result": {"status": "BBB"},
    #        "status": "BBB",
    #    }

    if resp_dict["return_value"] == ExitCode.NORMAL:
        logger.info(f'_command_cancel() is successful. designID = {arg.design_id}, status = {resp_dict["status"]}')
        print("Success.")
        print(f'status = {resp_dict["status"]}')
    else:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        print(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', file=sys.stderr)

    sys.exit(resp_dict["return_value"])


def _command_delete(arg: object, configs: ConfigLoader, logger: Logger) -> None:
    """Handler function for deleting layout design results

    Args:
        arg (object): Argument information at command execution
        configs (ConfigLoader): Configuration file information
        logger (Logger): Log output object
    """
    logger.info(f"_command_delete() is called. design_engine: {arg.design_engine}, design_id: {arg.design_id}")

    if arg.design_id is not None and arg.design_id == "":
        logger.error(
            "E20001: Invalid value is specified: --design-id.",
            stack_info=False,
        )
        print("E20001: Invalid value is specified: --design-id.", file=sys.stderr)
        sys.exit(ExitCode.ARGUMENT_ERR)

    design_engine = _check_design_engine(configs=configs, arg=arg.design_engine)

    _check_design_engine_in_plugin(plugin, logger, design_engine)

    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.delete_design(plugin, design_engine, arg.design_id)
    # Example of resp_dict
    #    resp_dict = {
    #        "return_value": 0,
    #        "status_code": 200,
    #        "error_code": "error_code_data",
    #        "error_message": "error_message_data",
    #    }

    if resp_dict["return_value"] == ExitCode.NORMAL:
        logger.info(f"_command_delete() is successful. designID = {arg.design_id}")
        print("Success.")
    else:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        print(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', file=sys.stderr)

    sys.exit(resp_dict["return_value"])


def _command_get_design_engines(arg: object, configs: ConfigLoader, logger: Logger) -> None:
    """Handler function for retrieving available design engines.

    Args:
        arg (object): Argument information at command execution
        configs (ConfigLoader): Configuration file information
        logger (Logger): Log output object
    """
    logger.info("_command_get_design_engines() is called.")

    result = plugin.get_design_engines_info(configs.plugin_configs["default"])

    logger.info("_command_get_design_engines() is successful.")
    logger.debug_body(f"_command_get_design_engines() is successful. result: {result}")
    print(json.dumps(result, indent=4))

    sys.exit(ExitCode.NORMAL)


class CommandLine(cli.AbstractBaseCommandLine):
    """Class for command-line interface"""

    def __init__(self, description: str, configs: ConfigLoader, logger: Logger) -> None:
        """Constructor

        Args:
            description (str): Command description"
            configs (ConfigLoader): Configuration file information
            logger (Logger): Log output object
        """
        super().__init__(description)
        self.configs = configs
        self.logger = logger

    def run(self) -> None:
        """Main process handling of command execution"""
        if hasattr(self.args, "handler"):
            self.args.handler(self.args, self.configs, self.logger)
        else:
            # Output help if no subcommand is specified.
            self.parser.print_help()

    def _add_arguments(self) -> None:
        """Setting command-line arguments"""
        subparsers = self.parser.add_subparsers()

        # Layout design request
        parser_req = subparsers.add_parser("request", help="see `request -h`")
        parser_req.add_argument(
            "--request-resource",
            type=str,
            help="""
                Specify the path to JSON file that describes the resource requirements of the service set.
                REQUEST_RESOURCE_FILE_PATH can be an absolute path or a path relative to command execution directory.
            """,
            metavar="REQUEST_RESOURCE_FILE_PATH",
            required=False,
        )
        parser_req.add_argument(
            "--service-list",
            type=str,
            help="""
                Specify the path to the JSON file that contains the information about the service.
                SERVICE_LIST_FILE_PATH can be an absolute path or a path relative to the command execution directory.
            """,
            metavar="SERVICE_LIST_FILE_PATH",
            required=False,
        )
        parser_req.add_argument(
            "--target-service-list",
            type=str,
            help="""
                Specify the path to the JSON file
                that contains the information about the target service.
                TARGET_SERVICE_LIST_FILE_PATH can be an absolute path
                or a path relative to the command execution directory.
                If --overall-design is specified,
                the JSON file designated by this option will not be utilized.
                If --overall-design is not specified,
                you must also provide the services to be included in the partial design using this option.
            """,
            metavar="TARGET_SERVICE_LIST_FILE_PATH",
            required=False,
        )
        parser_req.add_argument(
            "--resource-group-id",
            type=str,
            help="""
                Specify the ID of the resource group to be designed.
                RESOURCE_GROUP_ID can accept multiple resource group IDs in string format.
                Default is all resource group IDs.
            """,
            metavar="RESOURCE_GROUP_ID,RESOURCE_GROUP_ID,...,RESOURCE_GROUP_ID",
            required=False,
        )
        parser_req.add_argument(
            "--design-engine",
            type=str,
            help="""
                Specify the design engine name you want to design.
                DESIGN_ENGINE can be in string format.
                Default is the plugin.default value written to the configuration file of the layout design.
            """,
            metavar="DESIGN_ENGINE",
            required=False,
        )
        parser_req.add_argument(
            "--no-condition",
            action="store_true",
            help="""
                Specify this option without arguments if you want to skip generating conditions in the design results.
                If this option is specified, conditions in the design results is omitted.
            """,
            required=False,
        )
        parser_req.add_argument(
            "--overall-design",
            action="store_true",
            help="""
                Specify this option without arguments if you want to design for all services.
                If this option is specified, all nodes will be targeted for design.
                If this option is not specified,
                the nodes in the partial design target service list specified
                by --target-service-list will be targeted for design.
            """,
            required=False,
        )
        parser_req.set_defaults(handler=_command_req)

        # Retrieve design results
        parser_get = subparsers.add_parser("get", help="see `get -h`")
        parser_get.add_argument(
            "--design-engine",
            type=str,
            help="""
                Specify the design engine name you want to design.
                DESIGN_ENGINE can be in string format.
                Default is the plugin.default value written to the configuration file of the layout design.
            """,
            metavar="DESIGN_ENGINE",
            required=False,
        )
        parser_get.add_argument(
            "--design-id",
            type=str,
            help="""
                Specify the design ID of the design result you want to obtain.
                DESIGN_ID can be in string format.
                If no design ID is specified, multiple design results will be returned.
            """,
            metavar="DESIGN_ID",
            required=False,
        )
        parser_get.add_argument(
            "--fields",
            type=str,
            help="""
                Specify the items to be included in the return information.
                If not specified, those items are not included. set [design | conditions | procedures].
                This option cannot be specified if DESIGN_ID is specified.
            """,
            metavar="ITEM,ITEM,...,ITEM",
            required=False,
        )
        parser_get.add_argument(
            "--limit",
            type=int,
            help="""
                Specify the number of records to retrieve.
                LIMIT can be an integer value greater than or equal to 1.
                Default is 100. This option cannot be specified if DESIGN_ID is specified.
            """,
            metavar="LIMIT",
            required=False,
        )
        parser_get.add_argument(
            "--offset",
            type=int,
            help="""
                Specify the starting point from which to start the retrieval of records.
                OFFSET can be an integer value greater than or equal to 0.
                Default is 0. This option cannot be specified if DESIGN_ID is specified.
            """,
            metavar="OFFSET",
            required=False,
        )
        parser_get.add_argument(
            "--sort-by",
            type=str,
            help="""
                Specify the attribute by which the records should be sorted.
                ITEM can be from the following types : [startedAt | endedAt].
                Default is startedAt. This option cannot be specified if DESIGN_ID is specified.
            """,
            metavar="ITEM",
            required=False,
        )
        parser_get.add_argument(
            "--order-by",
            type=str,
            help="""
                Specify whether records should be sorted in ascending or descending order.
                ORDER can be from the following types : [asc | desc].
                Default is desc. This option cannot be specified if DESIGN_ID is specified.
            """,
            metavar="ORDER",
            required=False,
        )
        parser_get.add_argument(
            "--status",
            type=str,
            help="""
                Specify the status value to filter your search records.
                Several STATUS can be from the following types
                                     : [COMPLETED | IN_PROGRESS | FAILED | CANCELING | CANCELED].
                Default is All STATUS. This option cannot be specified if DESIGN_ID is specified.
            """,
            metavar="STATUS,STATUS,...,STATUS",
            required=False,
        )
        parser_get.add_argument(
            "--output",
            type=str,
            help="""
                Specify the JSON file path to which you want to output the acquired design results.
                OUTPUT_FILE_PATH can be an absolute path or a path relative to the command execution directory.
                If not specified, design results will be output in JSON format to the standard output of the command.
                If the specified JSON file path already exists, it will be overwritten.
            """,
            metavar="OUTPUT_FILE_PATH",
            required=False,
        )
        parser_get.set_defaults(handler=_command_get)

        # Layout design cancellation
        parser_cancel = subparsers.add_parser("cancel", help="see `cancel -h`")
        parser_cancel.add_argument(
            "--design-id",
            type=str,
            help="""
                Specify the running design ID you want to cancel.
                DESIGN_ID can be in string format.
            """,
            metavar="DESIGN_ID",
            required=True,
        )
        parser_cancel.add_argument(
            "--design-engine",
            type=str,
            help="""
                Specify the design engine name you want to design.
                DESIGN_ENGINE can be in string format.
                Default is the plugin.default value written to the configuration file of the layout design.
            """,
            metavar="DESIGN_ENGINE",
            required=False,
        )
        parser_cancel.set_defaults(handler=_command_cancel)

        # Delete design results
        parser_delete = subparsers.add_parser("delete", help="see `delete -h`")
        parser_delete.add_argument(
            "--design-id",
            type=str,
            help="""
                Specify the design ID of the design result you want to delete.
                DESIGN_ID can be in string format.
            """,
            metavar="DESIGN_ID",
            required=True,
        )
        parser_delete.add_argument(
            "--design-engine",
            type=str,
            help="""
                Specify the design engine name you want to design.
                DESIGN_ENGINE can be in string format.
                Default is the plugin.default value written to the configuration file of the layout design.
            """,
            metavar="DESIGN_ENGINE",
            required=False,
        )
        parser_delete.set_defaults(handler=_command_delete)

        parser_get_design_engines = subparsers.add_parser("get-design-engines", help="see `get-design-engines -h`")
        parser_get_design_engines.set_defaults(handler=_command_get_design_engines)


def main():
    """entry point"""
    # Load configuration file
    try:
        configs = ConfigLoader(
            package=PACKAGE_NAME,
            layout_design_config_file=LAYOUT_DESIGN_CONFIG_FILE,
            log_config_file=LOG_CONFIG_FILE,
        )
    except Exception as e:
        print(e, file=sys.stderr)
        sys.exit(ExitCode.CONFIG_ERR)

    # Log configuration
    try:
        logger = Logger(configs.log_configs)
    except Exception:
        print(
            f'E20006: {ErrMsg.E20006_detail.format("Failed in log initialization.")}',
            file=sys.stderr,
        )
        sys.exit(ExitCode.INTERNAL_ERR)

    # Plugin files load process
    global plugin
    try:
        plugin = Plugin(BaseDesignEnginePlugin)
    except PluginProcessException as err:
        message = ErrMsg.E20008.format("Failed to load the plugin file. " + str(err))
        print(f"E20008: {message}", file=sys.stderr)
        sys.exit(ExitCode.PLUGIN_RELATED_ERR)
    except Exception as err:
        message = ErrMsg.E20008.format("Failed to load the plugin file. " + str(err))
        print(f"E20008: {message}", file=sys.stderr)
        sys.exit(ExitCode.PLUGIN_RELATED_ERR)

    # Log the contents of the configuration file
    logger.debug(f"configs.log_configs: {configs.log_configs}")
    logger.debug(f"configs.layout_design_configs: {configs.layout_design_configs}")
    logger.debug(f"configs.policy_manager_configs: {configs.policy_manager_configs}")

    # Argument validation(argparse)
    cmd = CommandLine("Command for layout design.", configs, logger)
    cmd.run()


if __name__ == "__main__":  # pragma: no cover
    main()
