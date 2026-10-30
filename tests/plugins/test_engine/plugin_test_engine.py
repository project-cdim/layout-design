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
"""Plugin file for test"""

import logging
import logging.handlers

from common.base import BaseDesignEnginePlugin
from common.request_params_enum import RequestParams

logger = logging.getLogger("plugin_test_engine")
logger.setLevel(logging.INFO)


class TestEnginePlugin(BaseDesignEnginePlugin):
    """Design Engine Plugin"""

    design_engine = "test_engine"
    description = "Design engine for testing."
    request_params = [
        RequestParams.TARGET_NODE_IDS,
        RequestParams.NODES,
        RequestParams.RESOURCES,
        RequestParams.REQUEST_ID,
    ]

    def __init__(self) -> None:
        pass

    def request_design(self, request_data: dict):
        return super().request_design(request_data)

    def get_design(self, design_id):
        return super().get_design(design_id)

    def get_all_design(self, fields, limit, offset, sort_by, order_by, status):
        return super().get_all_design(fields, limit, offset, sort_by, order_by, status)

    def cancel_design(self, design_id):
        return super().cancel_design(design_id)

    def delete_design(self, design_id):
        return super().delete_design(design_id)
