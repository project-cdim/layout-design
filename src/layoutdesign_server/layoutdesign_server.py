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
"""Layout design HTTP server
Layout design HTTP server processing
"""

import sys
from http import HTTPStatus
from typing import List, Optional

import uvicorn
from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from jsonschema import ValidationError, validate
from pydantic import BaseModel  # pylint: disable=E0611
from starlette.middleware.cors import CORSMiddleware

from common.base import BaseDesignEnginePlugin
from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.const import (
    LAYOUT_DESIGN_CONFIG_FILE,
    LIMIT_DEFAULT,
    LIMIT_MIN,
    LOG_CONFIG_FILE,
    OFFSET_DEFAULT,
    OFFSET_MIN,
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

app = FastAPI(redirect_slashes=False)
BASEURL = "/cdim/api/v1/"
JSON_RESPONSE_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Content-Type": "application/json; charset=utf-8",
}


class RequestData(BaseModel):
    """Data model to store resourceGroupIDs, serviceSetRequestResources, colocateGroups, and services

    Args:
        BaseModel (object): A base class for creating Pydantic models.
    """

    resourceGroupIDs: Optional[list] = None
    requestID: str = ""
    noCondition: bool = False
    partialDesign: bool = True
    serviceSetRequestResources: list = []
    colocateGroups: dict = {}
    services: list = []
    targetServices: list = []


# Added to bypass CORS
app.add_middleware(
    CORSMiddleware,
    # Configuration to allow responses
    allow_origins=["*"],
    # Configuration to allow credentials (Cookies, authorization headers, and client certificates) with CORS requests
    allow_credentials=True,
    # Configuration to allow request methods with CORS requests
    allow_methods=["*"],
    # Configuration to allow headers with CORS requests
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
def validate_request_handler(request: Request, exc: RequestValidationError):  # pylint: disable=W0613
    """Invoke and return a response when a validation error occurs"""
    logger.error(f"E20001: {exc.errors()}")
    return JSONResponse(
        content={"code": "E20001", "message": str(exc.errors())},
        status_code=HTTPStatus.BAD_REQUEST.value,
        headers=JSON_RESPONSE_HEADERS,
    )


def _check_fields(fields: list[str]):
    """Fields validation check

    Args:
        fields (list[str]): Values entered in fields

    Raises:
        ValidationError: Validation error

    Returns:
        list[str]: Checked fields
    """
    try:
        if fields is not None:
            validate(fields, fields_schema)
    except Exception as err:
        logger.error(str(err))
        raise ValidationError("query name: fields") from err
    return fields


def _check_limit(limit: int):
    """Limit validation check

    Args:
        limit (int): Values entered in the limit

    Raises:
        ValueError: Value error (correct type but invalid value)

    Returns:
        int: Checked limit (Return a default value if no limit is specified)
    """
    if limit is None:
        return LIMIT_DEFAULT
    elif limit < LIMIT_MIN:
        raise ValueError("query name: limit")
    return limit


def _check_offset(offset: int):
    """Offset validation check

    Args:
        offset (int): Values entered in the offset

    Raises:
        ValueError: Value error (correct type but invalid value)

    Returns:
        int: Checked offset (Return a default value if no offset is specified)
    """
    if offset is None:
        return OFFSET_DEFAULT
    elif offset < OFFSET_MIN:
        raise ValueError("query name: offset")
    return offset


def _check_sort_by(sort_by: str):
    """Sort by validation check

    Args:
        sort_by (str): Values entered in the sortby

    Raises:
        ValidationError: Validation error

    Returns:
        str: Checked sort_by (Return a default value if no sort by is specified)
    """
    try:
        if sort_by is None:
            return SORT_BY_DEFAULT
        else:
            validate(sort_by, sort_by_schema)
    except Exception as err:
        logger.error(str(err))
        raise ValidationError("query name: sortBy") from err
    return sort_by


def _check_order_by(order_by: str):
    """Order by validation check

    Args:
        order_by (str): Values entered in the order by

    Raises:
        ValidationError: Validation error

    Returns:
        str: Checked order by (Return a default value if no order by is specified)
    """
    try:
        if order_by is None:
            return ORDER_BY_DEFAULT
        else:
            validate(order_by, order_by_schema)
    except Exception as err:
        logger.error(str(err))
        raise ValidationError("query name: orderBy") from err
    return order_by


def _check_status(status: list[str]):
    """Status validation check

    Args:
        status (list[str]): Values entered in the status

    Raises:
        ValidationError: Validation error

    Returns:
        list[str]: Checked status
    """
    try:
        if status is not None:
            validate(status, status_schema)
    except Exception as err:
        logger.error(str(err))
        raise ValidationError("query name: status") from err
    return status


def _check_design_engine(configs: ConfigLoader, arg: object):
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
        return JSONResponse(
            status_code=HTTPStatus.BAD_REQUEST.value,
            content={
                "code": "E20001",
                "message": message,
            },
            headers=JSON_RESPONSE_HEADERS,
        )
    return None


@app.get(
    BASEURL + "layout-designs/design-engines",
    response_class=JSONResponse,
)
def get_design_engines():
    """Retrieve available design engine metadata.

    Returns:
        JSONResponse: JSON response
    """
    logger.info("get_design_engines() is called.")

    result = plugin.get_design_engines_info(configs.plugin_configs["default"])

    logger.info("get_design_engines() was successful.")
    logger.debug_body(f"get_design_engines() was successful. result: {result}")

    return JSONResponse(
        status_code=HTTPStatus.OK.value,
        content=result,
        headers=JSON_RESPONSE_HEADERS,
    )


@app.get(
    BASEURL + "layout-designs",
    response_class=JSONResponse,
)
def get_all_design(
    designEngine: str = Query(None),
    fields: List[str] = Query(None),
    limit: int = Query(None),
    offset: int = Query(None),
    sortBy: str = Query(None),
    orderBy: str = Query(None),
    status: List[str] = Query(None),
):  # pylint: disable=C0103
    """Retrieve a list of configuration design results

    Args:
        designEngine (str): target design engine name.
        fields (list): Fields to be included in design results. In case of None, all fields will be retrieved.
        limit (int): Number of design results to be retrieved.  In case of None, default value will be used.
        offset (int): Starting position for retrieving designs results. In case of None, default value will be used.
        sortBy (string): FIeld to sort design results by. In case of None, default value will be used.
        orderBy (string): Order for sorting design results. In case of None, default value will be used.
        status (list): List of statuses of design results to be retrieved.

    Returns:
        JSONResponse: JSON response
    """
    logger.info(
        f"get_all_design() is called. designEngine: {designEngine}, fields: {fields}, limit: {limit}, "
        f"offset: {offset}, sortBy: {sortBy}, orderBy: {orderBy}, status: {status}"
    )

    query_params = dict()
    try:
        query_params["fields"] = _check_fields(fields)
        query_params["limit"] = _check_limit(limit)
        query_params["offset"] = _check_offset(offset)
        query_params["sort_by"] = _check_sort_by(sortBy)
        query_params["order_by"] = _check_order_by(orderBy)
        query_params["status"] = _check_status(status)
    except (ValueError, ValidationError) as err:
        logger.error(
            f"E20001: Invalid value is specified for query parameters. {err}",
            stack_info=False,
        )
        return JSONResponse(
            content={
                "code": "E20001",
                "message": f"Invalid value is specified for query parameters. {err}",
            },
            status_code=HTTPStatus.BAD_REQUEST.value,
            headers=JSON_RESPONSE_HEADERS,
        )

    design_engine = _check_design_engine(configs, designEngine)

    check_result = _check_design_engine_in_plugin(plugin, logger, design_engine)
    if check_result is not None:
        return check_result

    # Execute retrieval of configuration design results list
    ldm = LayoutDesignMgr(configs, logger)
    # Use get_design() with design_id set to None to retrieve the list.
    resp_dict = ldm.get_design(plugin, design_engine, design_id=None, query_params=query_params)
    # Example of resp_dict
    # resp_dict = {
    #    "return_value": 0,
    #    "status_code": 200,
    #    "error_code": "error_code_data",
    #    "error_message": "error_message_data",
    #    "result": {"count": 1, "designs": "CCC"},
    # }

    if resp_dict["return_value"] != ExitCode.NORMAL:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        return JSONResponse(
            status_code=resp_dict["status_code"],
            content={
                "code": resp_dict["error_code"],
                "message": resp_dict["error_message"],
            },
            headers=JSON_RESPONSE_HEADERS,
        )

    logger.info("get_all_design() was successful.")
    logger.debug_body(f'get_all_design() was successful. resp_dict["result"]: {resp_dict["result"]}')

    return JSONResponse(
        status_code=resp_dict["status_code"],
        content=resp_dict["result"],
        headers=JSON_RESPONSE_HEADERS,
    )


@app.get(
    BASEURL + "layout-designs/{designID}",
    response_class=JSONResponse,
)
def get_design(designID: str, designEngine: str = Query(None)):
    """Retrieve layout design results

    Args:
        designID (str): DesignID
        designEngine(str): Target design engine name.

    Returns:
        JSONResponse: JSON response
    """
    logger.info(f"get_design() is called. designID: {designID}, designEngine: {designEngine}")

    design_engine = _check_design_engine(configs, designEngine)

    check_result = _check_design_engine_in_plugin(plugin, logger, design_engine)
    if check_result is not None:
        return check_result

    # Execute retrieve layout design results
    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.get_design(plugin, design_engine, designID, {})
    # Example of resp_dict
    # resp_dict = {
    #    "return_value": 0,
    #    "status_code": 200,
    #    "error_code": "error_code_data",
    #    "error_message": "error_message_data",
    #    "result": {"data": "BBB", "status": "CCC"},
    # }

    if resp_dict["return_value"] != ExitCode.NORMAL:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        return JSONResponse(
            status_code=resp_dict["status_code"],
            content={
                "code": resp_dict["error_code"],
                "message": resp_dict["error_message"],
            },
            headers=JSON_RESPONSE_HEADERS,
        )

    logger.info(f"get_design() was successful. designID = {designID}")
    logger.debug_body(f'get_design() was successful. designID = {designID}, resp_dict["result"]: {resp_dict["result"]}')

    content_data = resp_dict["result"].copy()
    content_data["designID"] = designID
    return JSONResponse(
        status_code=resp_dict["status_code"],
        content=content_data,
        headers=JSON_RESPONSE_HEADERS,
    )


@app.post(BASEURL + "layout-designs", response_class=JSONResponse)
def post_design(requestdata: RequestData, designEngine: str = Query(None)):
    """Request design

    Args:
        requestdata (RequestData): Input data.
        designEngine (str): target design engine name.

    Returns:
        JSONResponse: JSON response include design ID.
    """
    logger.info(f"post_design() is called. designEngine: {designEngine}")
    logger.info_body(f"post_design() is called. designEngine: {designEngine}, request param requestdata: {requestdata}")

    # Validate input information
    try:
        if requestdata.services:
            validate(requestdata.services, services_schema)
    except Exception as err:
        logger.error("E20001: Invalid value is specified for services.", stack_info=False)
        logger.error(str(err))
        return JSONResponse(
            status_code=HTTPStatus.BAD_REQUEST.value,
            content={
                "code": "E20001",
                "message": "Invalid value is specified for services.",
            },
            headers=JSON_RESPONSE_HEADERS,
        )
    try:
        if requestdata.targetServices:
            validate(requestdata.targetServices, services_schema)
    except Exception as err:
        logger.error("E20001: Invalid value is specified for targetServices.", stack_info=False)
        logger.error(str(err))
        return JSONResponse(
            status_code=HTTPStatus.BAD_REQUEST.value,
            content={
                "code": "E20001",
                "message": "Invalid value is specified for targetServices.",
            },
            headers=JSON_RESPONSE_HEADERS,
        )
    try:
        if requestdata.serviceSetRequestResources:
            validate(requestdata.serviceSetRequestResources, serviceSetRequestResources_schema)
    except Exception as err:
        logger.error(
            "E20001: Invalid value is specified for serviceSetRequestResources.",
            stack_info=False,
        )
        logger.error(str(err))
        return JSONResponse(
            status_code=HTTPStatus.BAD_REQUEST.value,
            content={
                "code": "E20001",
                "message": "Invalid value is specified for serviceSetRequestResources.",
            },
            headers=JSON_RESPONSE_HEADERS,
        )
    try:
        if requestdata.colocateGroups:
            validate(requestdata.colocateGroups, colocateGroups_schema)
    except Exception as err:
        logger.error(
            "E20001: Invalid value is specified for colocateGroups.",
            stack_info=False,
        )
        logger.error(str(err))
        return JSONResponse(
            status_code=HTTPStatus.BAD_REQUEST.value,
            content={
                "code": "E20001",
                "message": "Invalid value is specified for colocateGroups.",
            },
            headers=JSON_RESPONSE_HEADERS,
        )

    try:
        if requestdata.resourceGroupIDs:
            validate(requestdata.resourceGroupIDs, resourceGroupIDs_schema)
    except Exception as err:
        logger.error("E20001: Invalid value is specified for resourceGroupIDs.", stack_info=False)
        logger.error(str(err))
        return JSONResponse(
            status_code=HTTPStatus.BAD_REQUEST.value,
            content={
                "code": "E20001",
                "message": "Invalid value is specified for resourceGroupIDs.",
            },
            headers=JSON_RESPONSE_HEADERS,
        )

    design_engine = _check_design_engine(configs, designEngine)

    check_result = _check_design_engine_in_plugin(plugin, logger, design_engine)
    if check_result is not None:
        return check_result

    # Implement request_design
    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.request_design(
        plugin,
        requestdata.serviceSetRequestResources,
        requestdata.colocateGroups,
        requestdata.services,
        requestdata.targetServices,
        requestdata.requestID,
        design_engine,
        requestdata.resourceGroupIDs,
        requestdata.noCondition,
        requestdata.partialDesign,
    )
    # Example of resp_dict
    # resp_dict = {
    #    "return_value": 0,
    #    "status_code": 202,
    #    "error_code": "error_code_data",
    #    "error_message": "error_message_data",
    #    "designID": "xxxxxxxxx",
    # }

    if resp_dict["return_value"] != ExitCode.NORMAL:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        return JSONResponse(
            status_code=resp_dict["status_code"],
            content={
                "code": resp_dict["error_code"],
                "message": resp_dict["error_message"],
            },
            headers=JSON_RESPONSE_HEADERS,
        )

    logger.info(f'post_design() was successful. Start designing. designID = {resp_dict["designID"]}')
    return JSONResponse(
        status_code=resp_dict["status_code"],
        content={"designID": resp_dict["designID"]},
        headers=JSON_RESPONSE_HEADERS,
    )


@app.put(BASEURL + "layout-designs/{designID}")
def put_design(designID: str, action: Optional[str] = None, designEngine: str = Query(None)):
    """Design status change request

    Args:
        designID (str): DesignID
        action (Optional[str], optional): Action. Defaults to None.
        designEngine (str): target design engine name.

    Returns:
        JSONResponse: JSON response
    """
    logger.info(f"put_design() is called. designID: {designID}, action: {action}, designEngine: {designEngine}")

    if action is None:
        return JSONResponse(
            content={
                "code": "E20001",
                "message": "Following query parameters are required. query name: action",
            },
            status_code=HTTPStatus.BAD_REQUEST.value,
            headers=JSON_RESPONSE_HEADERS,
        )

    if action != "cancel":
        return JSONResponse(
            content={
                "code": "E20001",
                "message": "Invalid value is specified for query parameters. query name: action",
            },
            status_code=HTTPStatus.BAD_REQUEST.value,
            headers=JSON_RESPONSE_HEADERS,
        )

    design_engine = _check_design_engine(configs, designEngine)

    check_result = _check_design_engine_in_plugin(plugin, logger, design_engine)
    if check_result is not None:
        return check_result

    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.put_design(plugin, design_engine, designID)
    # Example of resp_dict
    # resp_dict = {
    #    "return_value": 0,
    #    "status_code": 200,
    #    "error_code": "error_code_data",
    #    "error_message": "error_message_data",
    #    "result": {"status": "BBB"}
    #    "status": "BBB",
    # }

    if resp_dict["return_value"] != ExitCode.NORMAL:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        return JSONResponse(
            status_code=resp_dict["status_code"],
            content={
                "code": resp_dict["error_code"],
                "message": resp_dict["error_message"],
            },
            headers=JSON_RESPONSE_HEADERS,
        )

    logger.info(f"put_design() was successful. designID: {designID}, action: {action}")
    logger.debug_body(
        f"put_design() was successful. designID: {designID}, action: {action},"
        f" resp_dict['result']: {resp_dict['result']}"
    )

    return JSONResponse(
        status_code=resp_dict["status_code"],
        content=resp_dict["result"],
        headers=JSON_RESPONSE_HEADERS,
    )


@app.delete(
    BASEURL + "layout-designs/{designID}",
    response_class=JSONResponse,
)
def delete_design(designID: str, designEngine: str = Query(None)):
    """Delete layout design results

    Args:
        designID (str): DesignID
        designEngine (str): target design engine name.

    Returns:
        JSONResponse: JSON response
    """
    logger.info(f"delete_design() is called. designID: {designID}, designEngine: {designEngine}")

    design_engine = _check_design_engine(configs, designEngine)

    check_result = _check_design_engine_in_plugin(plugin, logger, design_engine)
    if check_result is not None:
        return check_result

    # Execute delete layout design results
    ldm = LayoutDesignMgr(configs, logger)
    resp_dict = ldm.delete_design(plugin, design_engine, designID)
    # Example of resp_dict
    # resp_dict = {
    #    "return_value": 0,
    #    "status_code": 204,
    #    "error_code": "error_code_data",
    #    "error_message": "error_message_data",
    # }

    if resp_dict["return_value"] != ExitCode.NORMAL:
        logger.error(f'{resp_dict["error_code"]}: {resp_dict["error_message"]}', stack_info=False)
        return JSONResponse(
            status_code=resp_dict["status_code"],
            content={
                "code": resp_dict["error_code"],
                "message": resp_dict["error_message"],
            },
            headers=JSON_RESPONSE_HEADERS,
        )

    logger.info(f"delete_design() was successful. designID = {designID}")
    return Response(status_code=resp_dict["status_code"])


def main():
    """entry point"""
    # Load configuration file
    global configs
    try:
        configs = ConfigLoader(
            package=PACKAGE_NAME,
            layout_design_config_file=LAYOUT_DESIGN_CONFIG_FILE,
            log_config_file=LOG_CONFIG_FILE,
        )
    except Exception as err:  # pylint: disable=W0703
        print(err, file=sys.stderr)
        sys.exit(ExitCode.CONFIG_ERR)

    # Log configuration
    global logger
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

    # Output configuration file contents to log
    logger.debug(f"configs.log_configs: {configs.log_configs}")
    logger.debug(f"configs.layout_design_configs: {configs.layout_design_configs}")
    logger.debug(f"configs.policy_manager_configs: {configs.policy_manager_configs}")

    logger.info("Start uvicorn.run()")

    # Start uvicorn
    try:
        uvicorn.run(
            "layoutdesign_server.layoutdesign_server:app",
            host=configs.layout_design_configs["host"],
            port=configs.layout_design_configs["port"],
        )
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":  # pragma: no cover
    main()
