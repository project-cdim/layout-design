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
"""JSON schema for loading configuration files."""

log_config = {
    "required": ["version"],
    "type": "object",
    "properties": {
        "version": {
            "type": "integer",
            "minimum": 0,
        },
        "formatters": {
            "type": ["object", "null"],
            "properties": {
                "standard": {
                    "type": ["object", "null"],
                    "properties": {
                        "format": {"type": "string"},
                        "datefmt": {"type": "string"},
                    },
                },
            },
        },
        "handlers": {
            "type": ["object", "null"],
            "properties": {
                "file": {
                    "type": ["object", "null"],
                    "properties": {
                        "class": {"type": "string"},
                        "level": {"type": "string"},
                        "formatter": {"type": "string"},
                        "filename": {"type": "string"},
                        "maxBytes": {
                            "type": "integer",
                            "minimum": 0,
                        },
                        "backupCount": {
                            "type": "integer",
                            "minimum": 0,
                        },
                        "encoding": {"type": "string"},
                    },
                },
                "console": {
                    "type": ["object", "null"],
                    "properties": {
                        "class": {"type": "string"},
                        "level": {"type": "string"},
                        "formatter": {"type": "string"},
                        "stream": {"type": "string"},
                    },
                },
                "body": {
                    "type": ["object", "null"],
                    "properties": {
                        "class": {"type": "string"},
                        "level": {"type": "string"},
                        "formatter": {"type": "string"},
                        "filename": {"type": "string"},
                        "maxBytes": {
                            "type": "integer",
                            "minimum": 0,
                        },
                        "backupCount": {
                            "type": "integer",
                            "minimum": 0,
                        },
                        "encoding": {"type": "string"},
                    },
                },
            },
        },
        "loggers": {
            "type": ["object", "null"],
            "properties": {
                "layout_design": {
                    "type": ["object", "null"],
                    "properties": {
                        "level": {"type": "string"},
                        "handlers": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    },
                },
                "layout_design_body": {
                    "type": ["object", "null"],
                    "properties": {
                        "level": {"type": "string"},
                        "handlers": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    },
                },
            },
        },
    },
}

layout_design_config = {
    "type": "object",
    "required": ["layout_design", "policy_manager", "configuration_manager", "plugin"],
    "properties": {
        "layout_design": {
            "type": "object",
            "required": ["host", "port"],
            "properties": {
                "host": {
                    "type": "string",
                },
                "port": {
                    "type": "integer",
                    "minimum": 0,
                },
            },
        },
        "policy_manager": {
            "type": "object",
            "required": ["uri"],
            "properties": {
                "uri": {"type": "string"},
                "timeout": {
                    "type": "integer",
                    "minimum": 0,
                },
            },
        },
        "configuration_manager": {
            "type": "object",
            "required": ["uri"],
            "properties": {
                "uri": {"type": "string"},
                "timeout": {
                    "type": "integer",
                    "minimum": 0,
                },
            },
        },
        "plugin": {
            "type": "object",
            "required": ["default"],
            "properties": {
                "default": {
                    "type": "string",
                },
            },
        },
        "server_connection": {
            "type": ["object", "null"],
            "properties": {
                "retry": {
                    "type": ["object", "null"],
                    "properties": {
                        "interval": {"type": "integer", "minimum": 0, "maximum": 60},
                        "max_count": {"type": "integer", "minimum": 0, "maximum": 10},
                    },
                },
            },
        },
    },
}
