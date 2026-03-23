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
"""JSON schema for services."""

services = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "description": {"type": "string"},
            "owner": {"type": "string"},
            "instances": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "serviceInstanceID": {"type": "string"},
                        "requestInstanceID": {"type": "string"},
                        "status": {
                            "type": "string",
                            "enum": ["READY", "DEPLOYING", "RUNNING", "STOPPED"],
                        },
                        "nodeID": {"type": "string"},
                    },
                },
            },
        },
    },
}
