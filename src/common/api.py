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
"""API related package"""

import json
from typing import Any

import requests
from tenacity import Retrying, retry_if_exception_type, stop_after_attempt, wait_fixed

from common.logger import Logger


class BaseApiClient:
    """Base class for executing API requests"""

    def __init__(self, logger: Logger, conn_retry_interval: int, conn_retry_max_count: int) -> None:
        """Constructor"""
        self.session = requests.session()
        self.logger = logger
        self.conn_retry_interval = conn_retry_interval
        self.conn_retry_max_count = conn_retry_max_count

    def _get(
        self,
        uri: str,
        params: dict = None,
        timeout_sec: int = None,
        headers: dict = None,
    ):
        """Executes the get method of the requests library and returns the request result
        Args:
            uri (str): The destination URI of the request. If not specified, the URI in the configuration file
            params (dict, optional): Query parameters. Defaults to None
            timeout_sec (int, optional): Timeout in seconds. Defaults to None
            headers (dict, optional): Header information. Defaults to None

        Returns:
            requests.Response: Response
        """
        for attempt in Retrying(
            retry=retry_if_exception_type(requests.exceptions.ConnectionError),
            stop=stop_after_attempt(self.conn_retry_max_count + 1),
            wait=wait_fixed(self.conn_retry_interval),
            reraise=True,
        ):
            with attempt:
                self._output_log(attempt, uri, params, "GET")
                response = self.session.get(uri, params=params, timeout=timeout_sec, headers=headers)
        return response

    def _post(
        self,
        uri: str,
        params: dict = None,
        data: Any = None,
        timeout_sec: int = None,
        headers: dict = None,
    ):
        """Executes the post method of the requests library and returns the request result.
        When the content-type of data corresponds to application/json, add the latter to the header

        Args:
            uri (str): The destination URI of the request. If not specified, the URI in the configuration file
            params (dict, optional): Set query parameters. Defaults to None
            data (dict, optional): Set the request body. Defaults to None
            timeout_sec (int, optional): Timeout in seconds. Defaults to None
            headers (dict, optional): Header information. Defaults to None

        Returns:
            requests.Response: Response
        """
        headers, data = self._modify_data_and_header(headers, data)
        for attempt in Retrying(
            retry=retry_if_exception_type(requests.exceptions.ConnectionError),
            stop=stop_after_attempt(self.conn_retry_max_count + 1),
            wait=wait_fixed(self.conn_retry_interval),
            reraise=True,
        ):
            with attempt:
                self._output_log(attempt, uri, params, "POST")
                response = self.session.post(uri, params=params, data=data, timeout=timeout_sec, headers=headers)
        return response

    def _put(
        self,
        uri: str,
        params: dict = None,
        data: dict = None,
        timeout_sec: int = None,
        headers: dict = None,
    ):
        """Executes the put method of the requests library and returns the request result
        When the content-type of data corresponds to application/json, add the latter to the header

        Args:
            uri (str): uri (str): The destination URI of the request. If not specified, the URI in the configuration file
            params (dict, optional): Set query parameters. Defaults to None
            data (dict, optional): Set the request body. Defaults to None
            timeout_sec (int, optional): Timeout in seconds. Defaults to None
            headers (dict, optional): Header information. Defaults to None

        Returns:
            requests.Response: Response
        """
        headers, data = self._modify_data_and_header(headers, data)
        for attempt in Retrying(
            retry=retry_if_exception_type(requests.exceptions.ConnectionError),
            stop=stop_after_attempt(self.conn_retry_max_count + 1),
            wait=wait_fixed(self.conn_retry_interval),
            reraise=True,
        ):
            with attempt:
                self._output_log(attempt, uri, params, "PUT")
                response = self.session.put(uri, params=params, data=data, timeout=timeout_sec, headers=headers)
        return response

    def _delete(
        self,
        uri: str,
        params: dict = None,
        data: dict = None,
        timeout_sec: int = None,
        headers: dict = None,
    ):
        """Executes the delete method of the requests library and returns the request result
        When the content-type of data corresponds to application/json, add the latter to the header

        Args:
            uri (str): The destination URI of the request. If not specified, the URI in the configuration file
            params (dict, optional): Set query parameters. Defaults to None
            data (dict, optional): Set the request body. Defaults to None
            timeout_sec (int, optional): Timeout in seconds. Defaults to None
            headers (dict, optional): Header information. Defaults to None

        Returns:
            requests.Response: Response
        """
        headers, data = self._modify_data_and_header(headers, data)
        for attempt in Retrying(
            retry=retry_if_exception_type(requests.exceptions.ConnectionError),
            stop=stop_after_attempt(self.conn_retry_max_count + 1),
            wait=wait_fixed(self.conn_retry_interval),
            reraise=True,
        ):
            with attempt:
                self._output_log(attempt, uri, params, "DELETE")
                response = self.session.delete(uri, params=params, data=data, timeout=timeout_sec, headers=headers)
        return response

    def _modify_data_and_header(self, headers: Any, data: Any) -> tuple[Any, Any]:
        """Modify data and headers appropriately for data that should be sent as application/json

        Args:
            headers (Any): Request headers
            data (Any): Request body

        Returns:
            tuple[Any, Any]: Correctly adjusted data and headers
        """

        # If the data is a dict, convert it to JSON and add "Content-Type": "application/json"
        add_header = {"Content-Type": "application/json"}
        if isinstance(data, dict):
            # If the data cannot be converted to a JSON string, do not add header
            try:
                data = json.dumps(data)
            except Exception:  # pylint: disable=broad-except
                add_header = None
        elif isinstance(data, str):
            try:
                _ = json.loads(data)
            except Exception:  # pylint: disable=broad-except
                add_header = None
        else:
            add_header = None
        if add_header:
            # If headers is None, initialize it as an empty dict and add the add_header items
            headers = headers if headers else {}
            headers = {**headers, **add_header}

        return headers, data

    def _output_log(self, attempt: Any, uri: str, params: dict, method: str):
        """output debug log

        Args:
            attempt (Any): Retry information
            uri (str): The URI for the request. If not specified, use the URI described in the configuration file.
            params (dict, optional): Set query parameters. Defaults to None.
            method (str): Run method
        """
        self.logger.debug(
            f"retry:{attempt.retry_state.attempt_number - 1}, URI:{uri}, params:{params}, method:{method}"
        )
