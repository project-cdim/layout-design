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
"""Request information name definition file available when request design"""

from enum import Enum


class RequestParams(Enum):
    """Defines the request information name that can be used when request design"""

    # List of node IDs to be designed
    TARGET_NODE_IDS = 1

    # List of nodes information
    NODES = 2

    # List of available resource information
    RESOURCES = 3

    # Request ID
    REQUEST_ID = 4

    # Option flags used when making design requests
    OPTION_FLAGS = 5

    # List of resource amounts required by the service set, which includes colocate groups.
    SERVICE_SET_REQUEST_RESOURCES = 6

    # List of service information
    SERVICES = 7

    # Dictionary of enabled policies
    POLICIES = 8
