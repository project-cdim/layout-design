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
"""Enum package for fixed values"""

from enum import IntEnum, StrEnum, _simple_enum

# Layout design setting file.
LAYOUT_DESIGN_CONFIG_FILE = "layoutdesign_config.yaml"
LOG_CONFIG_FILE = "layoutdesign_log_config.yaml"
PACKAGE_NAME = "config"

# Default value of design result list acquisition query parameters.
# limit
LIMIT_DEFAULT = 100

# offset
OFFSET_DEFAULT = 0

# sortBy
SORT_BY_DEFAULT = "startedAt"

# orderBy
ORDER_BY_DEFAULT = "desc"

# Value range of design result list acquisition query parameters.
# limit
LIMIT_MIN = 1

# offset
OFFSET_MIN = 0

# Query parameter name for design result acquisition and list acquisition log output.
# fields
OPTION_NAME_FIELDS = "--fields"

# limit
OPTION_NAME_LIMIT = "--limit"

# offset
OPTION_NAME_OFFSET = "--offset"

# sortBy
OPTION_NAME_SORT_BY = "--sort-by"

# orderBy
OPTION_NAME_ORDER_BY = "--order-by"

# status
OPTION_NAME_STATUS = "--status"


@_simple_enum(IntEnum)
class ExitCode:
    """Constant definition of return value."""

    def __new__(cls, value):
        obj = int.__new__(cls, value)
        obj._value_ = value
        return obj

    # Normal termination.
    NORMAL = 0

    # Argument error.
    ARGUMENT_ERR = 1

    # JSON format error.
    JSON_FORMAT_ERR = 2

    # Error returned from another function.
    OTHER_ERR = 3

    # Configuration file read error.
    CONFIG_ERR = 4

    # Connection error.
    CONNECTION_ERR = 5

    # Internal server error.
    INTERNAL_ERR = 6

    # Resource error.
    NO_RESOURCES_ERR = 7

    # Error in plugin-related processing.
    PLUGIN_RELATED_ERR = 8

    # Error returned from the plugin.
    PLUGIN_ERR = 9


@_simple_enum(StrEnum)
class ErrMsg:
    """Fixed error message definitions for each error code."""

    def __new__(cls, value):
        obj = str.__new__(cls, value)
        obj._value_ = value
        return obj

    E20002 = "Invalid {}."
    E20002_NOT_JSON = "Invalid {}. Not in JSON format."
    E20003 = "Error was returned from {}."
    E20004 = "Failed to load {}."
    E20005 = "Failed to connect to {}."
    E20006 = "Internal server error."
    E20006_detail = "Internal server error. {}"
    E20007 = "Design cannot be completed because the resource is not found."
    E20008 = "Error has occurred related to the plugin file. {}"
    E20009 = "Error was returned from {}."
