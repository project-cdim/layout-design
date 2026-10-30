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
"""JSON schema for serviceSetRequestResources."""

serviceSetRequestResources = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {
                "type": "string",
            },
            "serviceSetID": {
                "type": "string",
            },
            "serviceSetName": {
                "type": "string",
            },
            "serviceRequestResources": {
                "type": "array",
                "items": {
                    "properties": {
                        "id": {
                            "type": "string",
                        },
                        "serviceID": {
                            "type": "string",
                        },
                        "serviceName": {
                            "type": "string",
                        },
                        "colocateDenyGroupIDs": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "colocateRequireInstancesGroupIDs": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "shareServiceSet": {
                            "type": "boolean",
                        },
                        "shareService": {
                            "type": "boolean",
                        },
                        "colocateAllowInstancesGroupIDs": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "resource": {
                            "type": "object",
                            "properties": {
                                "operatingSystem": {
                                    "type": "string",
                                },
                                "instances": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "serviceInstanceID": {
                                                "type": "string",
                                            },
                                            "requestInstanceID": {
                                                "type": "string",
                                            },
                                            "redundant": {
                                                "type": "boolean",
                                            },
                                            "changed": {
                                                "type": "boolean",
                                            },
                                            "cpu": {
                                                "type": "object",
                                                "properties": {
                                                    "architecture": {
                                                        "type": "string",
                                                    },
                                                    "coreNumber": {
                                                        "type": "number",
                                                    },
                                                    "operatingSpeedMHz": {
                                                        "type": "number",
                                                    },
                                                },
                                            },
                                            "memory": {
                                                "type": "object",
                                                "properties": {
                                                    "size": {
                                                        "type": "number",
                                                    },
                                                    "operatingSpeedMHz": {
                                                        "type": "number",
                                                    },
                                                },
                                            },
                                            "storage": {
                                                "type": "object",
                                                "properties": {
                                                    "size": {
                                                        "type": "number",
                                                    },
                                                    "capableSpeedGbs": {
                                                        "type": "number",
                                                    },
                                                },
                                            },
                                            "gpu": {
                                                "type": "array",
                                                "items": {
                                                    "type": "object",
                                                    "properties": {
                                                        "architecture": {
                                                            "type": "string",
                                                        },
                                                        "coreNumber": {
                                                            "type": "number",
                                                        },
                                                        "operatingSpeedMHz": {
                                                            "type": "number",
                                                        },
                                                        "memorySize": {
                                                            "type": "number",
                                                        },
                                                        "deviceCount": {
                                                            "type": "number",
                                                        },
                                                    },
                                                },
                                            },
                                            "fpga": {
                                                "type": "object",
                                                "properties": {
                                                    "architecture": {
                                                        "type": "string",
                                                    },
                                                },
                                            },
                                            "networkInterface": {
                                                "type": "object",
                                                "properties": {
                                                    "bitRate": {
                                                        "type": "number",
                                                    },
                                                },
                                            },
                                            "graphicController": {
                                                "type": "object",
                                                "properties": {
                                                    "architecture": {
                                                        "type": "string",
                                                    },
                                                },
                                            },
                                            "virtualMedia": {
                                                "type": "object",
                                                "properties": {
                                                    "architecture": {
                                                        "type": "string",
                                                    },
                                                },
                                            },
                                            "accelerator": {
                                                "type": "object",
                                                "properties": {
                                                    "architecture": {
                                                        "type": "string",
                                                    },
                                                },
                                            },
                                            "dsp": {
                                                "type": "object",
                                                "properties": {
                                                    "architecture": {
                                                        "type": "string",
                                                    },
                                                },
                                            },
                                        },
                                    },
                                },
                            },
                        },
                    },
                },
            },
        },
    },
}
