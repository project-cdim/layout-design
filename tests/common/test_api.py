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
import os
import time
from unittest.mock import MagicMock, patch

import pytest
import requests
from pytest_httpserver import HeaderValueMatcher, HTTPServer
from werkzeug import Request, Response

from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.logger import Logger
from src.common.api import BaseApiClient

# NOTICE: Add the IP/HOST of the dummy server to the environment variable NO_PROXY
os.environ["NO_PROXY"] = "localhost"


def case_insensitive_compare(actual: str, expected: str) -> bool:
    """Function for verifying request headers"""
    return actual.lower() == expected.lower()


HeaderValueMatcher.DEFAULT_MATCHERS["Content-Type"] = case_insensitive_compare


@pytest.fixture(scope="session")
def httpserver_listen_address():
    """Method to set host and port of dummy server"""
    return "localhost", 8001


class DummayApiClient(BaseApiClient):
    """Dummy client for testing BaseApiClient"""

    def __init__(self, uri) -> None:
        self.test_configs = ConfigLoader(
            package="tests.config",
            layout_design_config_file="config_normal.yaml",
            log_config_file="log_config_normal.yaml",
        )
        self.test_logger = Logger(self.test_configs.log_configs)
        self.test_configs_interval = self.test_configs.server_connection_configs["interval"]
        self.test_configs_max_count = self.test_configs.server_connection_configs["max_count"]
        super().__init__(self.test_logger, self.test_configs_interval, self.test_configs_max_count)
        self.uri = uri

    def get(self, params=None, timeout_sec=None):
        return self._get(self.uri, params, timeout_sec)

    def post(self, params=None, data=None, timeout_sec=None):
        return self._post(self.uri, params=params, data=data, timeout_sec=timeout_sec)

    def put(self, params=None, data=None, timeout_sec=None):
        return self._put(self.uri, params=params, data=data, timeout_sec=timeout_sec)

    def delete(self, params=None, data=None, timeout_sec=None):
        return self._delete(self.uri, params=params, data=data, timeout_sec=timeout_sec)

    def _output_log(self, attempt=None, uri=None, params=None, method=None):
        pass


class TestBaseApiClient:
    """Base class for conducting API request tests"""

    @pytest.mark.parametrize(
        "params, payload",
        [
            (
                {"q_key": "q_val"},
                {"resp_key": "resp_val"},
            ),
            (
                None,
                {},
            ),
        ],
    )
    def test_get_request_is_possible(self, params, payload, httpserver: HTTPServer):
        # arrange
        # Set to respond_with_json if returning a response body
        httpserver.expect_request("/test", method="GET").respond_with_json(payload)

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.get(params=params)

        # assert
        assert response.status_code == 200
        assert json.loads(response.text) == payload

    def test_get_request_timeout_setting_is_effective(self, httpserver: HTTPServer):
        # arrange
        # When performing processing on the server side (e.g., wait for timeout), bind a method to respond_with_handler
        def sleeping(request):
            time.sleep(2)

        httpserver.expect_request("/test", method="GET").respond_with_handler(sleeping)

        # act/assert
        client = DummayApiClient(httpserver.url_for("/test"))
        with pytest.raises(requests.exceptions.ReadTimeout):
            client.get(timeout_sec=1)

    @pytest.mark.parametrize(
        "params, payload",
        [
            (
                {"q_key": "q_val"},
                {"resp_key": "resp_val"},
            ),
            (
                None,
                {},
            ),
        ],
    )
    @patch("common.api.requests.Session.get")
    def test_get_request_one_retry(self, mock_get, params, payload, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        def mock_success_response():
            response = MagicMock()
            response.status_code = 200
            response.text = payload
            return response

        mock_get.side_effect = [requests.exceptions.ConnectionError, mock_success_response()]

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.get(params=params)

        assert mock_get.call_count == 2
        assert response.status_code == 200
        assert response.text == payload

    @patch("common.api.requests.Session.get")
    def test_get_request_all_retry(self, mock_get, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_get.side_effect = requests.exceptions.ConnectionError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.get()
        except Exception as e:
            assert mock_get.call_count == 5
            assert isinstance(e, requests.exceptions.ConnectionError)

    @patch("common.api.requests.Session.get")
    def test_get_request_http_error(self, mock_get, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_get.side_effect = requests.exceptions.HTTPError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.get()
        except Exception as e:
            assert mock_get.call_count == 1
            assert isinstance(e, requests.exceptions.HTTPError)

    @pytest.mark.parametrize(
        "params, data",
        [
            (
                {"q_key": "q_val"},
                {"body_key": "body_val"},
            ),
            (
                None,
                None,
            ),
        ],
    )
    def test_post_request_is_possible(self, params, data, httpserver: HTTPServer):
        # arrange
        httpserver.clear()

        # If just returning a status code, set a requests.Response object with status_code using respond_with_response
        def response(request: Request):
            resp = Response().status_code = 201
            return resp

        # If there is JSON data, verify if "Content-Type": "application/json" is present in the header
        if data:
            httpserver.expect_request(
                "/test", method="POST", headers={"Content-Type": "application/json"}
            ).respond_with_response(Response("", status=201))
        else:
            httpserver.expect_request("/test", method="POST").respond_with_response(Response("", status=201))
        httpserver.check_assertions()
        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.post(params=params, data=data)

        # assert
        assert response.status_code == 201

    def test_post_request_timeout_setting_is_effective(self, httpserver: HTTPServer):
        # arrange
        httpserver.clear()

        def sleeping(request):
            time.sleep(2)

        httpserver.expect_request("/test", method="POST").respond_with_handler(sleeping)
        httpserver.check_assertions()
        # act/assert
        client = DummayApiClient(httpserver.url_for("/test"))
        with pytest.raises(requests.exceptions.ReadTimeout):
            client.post(timeout_sec=1)

    @pytest.mark.parametrize(
        "params, data",
        [
            (
                {"q_key": "q_val"},
                {"body_key": "body_val"},
            ),
            (
                None,
                None,
            ),
        ],
    )
    @patch("common.api.requests.Session.post")
    def test_post_request_one_retry(self, mock_post, params, data, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        def mock_success_response():
            response = MagicMock()
            response.designID = ""
            response.status_code = 201
            return response

        mock_post.side_effect = [requests.exceptions.ConnectionError, mock_success_response()]

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.post(params=params, data=data)

        assert mock_post.call_count == 2
        assert response.status_code == 201

    @patch("common.api.requests.Session.post")
    def test_post_request_all_retry(self, mock_post, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_post.side_effect = requests.exceptions.ConnectionError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.post()
        except Exception as e:
            assert mock_post.call_count == 5
            assert isinstance(e, requests.exceptions.ConnectionError)

    @patch("common.api.requests.Session.post")
    def test_post_request_http_error(self, mock_post, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_post.side_effect = requests.exceptions.HTTPError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.post()
        except Exception as e:
            assert mock_post.call_count == 1
            assert isinstance(e, requests.exceptions.HTTPError)

    @pytest.mark.parametrize(
        "params, data",
        [
            (
                {"q_key": "q_val"},
                {"body_key": "body_val"},
            ),
            (
                None,
                None,
            ),
        ],
    )
    def test_put_request_is_possible(self, params, data, httpserver: HTTPServer):
        # arrange
        httpserver.clear()
        # If just returning a status code, set a requests.Response object using respond_with_response
        # If there is JSON data, verify if "Content-Type": "application/json" is present in the header
        if data:
            httpserver.expect_request(
                "/test", method="PUT", headers={"Content-Type": "application/json"}
            ).respond_with_response(Response("", status=204))
        else:
            httpserver.expect_request("/test", method="PUT").respond_with_response(Response("", status=204))
        httpserver.check_assertions()
        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.put(params=params, data=data)

        # assert
        assert response.status_code == 204

    def test_put_request_timeout_setting_is_effective(self, httpserver: HTTPServer):
        # arrange
        httpserver.clear()

        def sleeping(request: Request):
            time.sleep(2)

        httpserver.expect_request("/test", method="PUT").respond_with_handler(sleeping)
        httpserver.check_assertions()

        # act/assert
        client = DummayApiClient(httpserver.url_for("/test"))

        with pytest.raises(Exception):
            client.put(timeout_sec=1)

    @pytest.mark.parametrize(
        "params, data",
        [
            (
                {"q_key": "q_val"},
                {"body_key": "body_val"},
            ),
            (
                None,
                None,
            ),
        ],
    )
    @patch("common.api.requests.Session.put")
    def test_put_request_one_retry(self, mock_put, params, data, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        def mock_success_response():
            response = MagicMock()
            response.status = ""
            response.status_code = 201
            return response

        mock_put.side_effect = [requests.exceptions.ConnectionError, mock_success_response()]

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.put(params=params, data=data)

        assert mock_put.call_count == 2
        assert response.status_code == 201

    @patch("common.api.requests.Session.put")
    def test_put_request_all_retry(self, mock_put, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_put.side_effect = requests.exceptions.ConnectionError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.put()
        except Exception as e:
            assert mock_put.call_count == 5
            assert isinstance(e, requests.exceptions.ConnectionError)

    @patch("common.api.requests.Session.put")
    def test_put_request_http_error(self, mock_put, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_put.side_effect = requests.exceptions.HTTPError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.put()
        except Exception as e:
            assert mock_put.call_count == 1
            assert isinstance(e, requests.exceptions.HTTPError)

    @pytest.mark.parametrize(
        "params, data",
        [
            (
                {"q_key": "q_val"},
                {"body_key": "body_val"},
            ),
            (
                None,
                None,
            ),
        ],
    )
    def test_delete_request_is_possible(self, params, data, httpserver: HTTPServer):
        # arrange
        httpserver.clear()
        # If just returning a status code, set a requests.Response object using respond_with_response
        # If there is JSON data, verify if "Content-Type": "application/json" is present in the header
        if data:
            httpserver.expect_request(
                "/test", method="DELETE", headers={"Content-Type": "application/json"}
            ).respond_with_response(Response("", status=204))
        else:
            httpserver.expect_request("/test", method="DELETE").respond_with_response(Response("", status=204))
        httpserver.check_assertions()
        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.delete(params=params, data=data)

        # assert
        assert response.status_code == 204

    def test_delete_request_timeout_setting_is_effective(self, httpserver: HTTPServer):
        # arrange
        httpserver.clear()

        def sleeping(request: Request):
            time.sleep(2)

        httpserver.expect_request("/test", method="DELETE").respond_with_handler(sleeping)
        httpserver.check_assertions()

        # act/assert
        client = DummayApiClient(httpserver.url_for("/test"))

        with pytest.raises(Exception):
            client.delete(timeout_sec=1)

    @pytest.mark.parametrize(
        "params, data",
        [
            (
                {"q_key": "q_val"},
                {"body_key": "body_val"},
            ),
            (
                None,
                None,
            ),
        ],
    )
    @patch("common.api.requests.Session.delete")
    def test_delete_request_one_retry(self, mock_delete, params, data, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        def mock_success_response():
            response = MagicMock()
            response.status_code = 204
            return response

        mock_delete.side_effect = [requests.exceptions.ConnectionError, mock_success_response()]

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        response = client.delete(params=params, data=data)

        assert mock_delete.call_count == 2
        assert response.status_code == 204

    @patch("common.api.requests.Session.delete")
    def test_delete_request_all_retry(self, mock_delete, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_delete.side_effect = requests.exceptions.ConnectionError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.delete()
        except Exception as e:
            assert mock_delete.call_count == 5
            assert isinstance(e, requests.exceptions.ConnectionError)

    @patch("common.api.requests.Session.delete")
    def test_delete_request_http_error(self, mock_delete, httpserver: HTTPServer):
        # arrange
        # Mocked Response
        mock_delete.side_effect = requests.exceptions.HTTPError

        # act
        client = DummayApiClient(httpserver.url_for("/test"))
        try:
            client.delete()
        except Exception as e:
            assert mock_delete.call_count == 1
            assert isinstance(e, requests.exceptions.HTTPError)

    @pytest.mark.parametrize(
        "data",
        [
            # If data is a dict
            {"q_key": "q_val"},
            # If data is a JSON string
            json.dumps(
                {"q_key": "q_val"},
            ),
        ],
    )
    @pytest.mark.parametrize(
        "headers",
        [
            # If not set
            None,
            # If an empty dict
            {},
            # If some other header is already set
            {"x-api-key": "xxxxxxxx"},
        ],
    )
    def test_modify_data_and_header_when_contenttype_is_application_json_headers_and_data_are_appropriately_modified(
        self, headers, data
    ):
        client = DummayApiClient("")
        res_header, res_data = client._modify_data_and_header(headers=headers, data=data)
        assert "Content-Type" in res_header
        assert res_header["Content-Type"] == "application/json"
        # Ensure other set keys do not disappear
        if isinstance(headers, dict) and len(headers.keys()) != 1:
            for key in headers.keys():
                assert res_header[key] == headers[key]
        # Ensure it is a JSON formatted stri
        json.loads(res_data)

    import logging

    @pytest.mark.parametrize(
        "data",
        [
            # Undefined
            None,
            # Incorrect value
            1,
            # A dict that contains data that can't be json.dumps
            {"logger": logging.getLogger()},
            # If not a JSON string
            "Not Json Strings.",
        ],
    )
    @pytest.mark.parametrize(
        "headers",
        [
            # If not set
            None,
            # If an empty dict
            {},
            # If some other header is already set
            {"x-api-key": "xxxxxxxx"},
        ],
    )
    def test_modify_data_and_header_when_contenttype_does_not_match_application_json_headers_and_data_are_not_modified(
        self, headers, data
    ):
        client = DummayApiClient("")
        res_header, res_data = client._modify_data_and_header(headers=headers, data=data)
        assert res_header == headers
        assert res_data == data
