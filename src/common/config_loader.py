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
"""Loading configuration file.
Define a class to load configuration files.
"""

import os

from jsonschema import validate

from common import config
from common.const import ErrMsg
from common.schemas.config_schema import layout_design_config, log_config

# Default definition.
STANDARD_FORMAT = "%(asctime)s %(levelname)s %(message)s"
STANDARD_DATEFMT = "%Y/%m/%d %H:%M:%S.%f"
FILE_CLASS = "logging.handlers.RotatingFileHandler"
FILE_LEVEL = "INFO"
FILE_FORMATTER = "standard"
FILE_FILENAME = "/var/log/cdim/app_layout_design.log"
FILE_MAXBYTES = 300000000
FILE_BACKUP_COUNT = 12
FILE_ENCODING = "utf-8"
BODY_FILENAME = "/var/log/cdim/app_layout_design_body.log"
BODY_MAXBYTES = 300000000
BODY_BACKUP_COUNT = 12
CONSOLE_CLASS = "logging.StreamHandler"
CONSOLE_LEVEL = "INFO"
CONSOLE_FORMATTER = "standard"
CONSOLE_STREAM = "ext://sys.stdout"
LOGGER_LEVEL = "INFO"
LOGGER_HANDLERS = ["file"]
LOGGER_HANDLERS_BODY = ["body"]
API_TIMEOUT_DEFAULT = 60
RETRY_INTERVAL_DEFAULT = 2
RETRY_MAX_COUNT_DEFAULT = 4


class LogConfigLoader(config.BaseConfig):
    """Configuration file loading class."""

    def __init__(self, package, log_config_file):
        """Initialization process.

        Args:
            package (str): package name
            log_config_file (str): log config file name

        Raises:
            Exception: If the log configuration file is invalid, missing required fields,
                       or the specified log directory does not exist.
        """
        try:
            super().__init__(package, log_config_file)
            validate(self._config, log_config)
            handlers = self._config.get("handlers", {})
            if handlers is None:
                handlers = {}
            # handlers.file
            file = handlers.get("file", {})
            if file is None:
                file = {}
            # handlers.file.filename
            filename = file.get("filename", FILE_FILENAME)
            if not filename:
                raise FileNotFoundError("Log filename is empty or None. Please set a valid file path.")
            log_dir = os.path.dirname(filename)
            if log_dir and not os.path.isdir(log_dir):
                raise FileNotFoundError(f"Directory not found at path: {log_dir}")

            # handlers.body
            body = handlers.get("body", {})
            if body is None:
                body = {}
            # handlers.body.filename
            body_filename = body.get("filename", BODY_FILENAME)
            if not body_filename:
                raise FileNotFoundError("Log filename is empty or None. Please set a valid file path.")
            body_log_dir = os.path.dirname(body_filename)
            if body_log_dir and not os.path.isdir(body_log_dir):
                raise FileNotFoundError(f"Directory not found at path: {body_log_dir}")
        except Exception as e:
            raise Exception("E20004: " + ErrMsg.E20004.format(log_config_file) + " " + str(e))

        # Setting default value.
        # Log definition.
        self.log_configs = {
            "version": self._config.get("version"),
            "formatters": {"standard": self._get_formatter_config()},
            "handlers": {
                "file": self._get_file_handler_config(),
                "console": self._get_console_handler_config(),
                "body": self._get_body_handler_config(),
            },
            "loggers": {
                "layout_design": self._get_logger_config("layout_design", LOGGER_HANDLERS),
                "layout_design_body": self._get_logger_config("layout_design_body", LOGGER_HANDLERS_BODY),
            },
        }

    def _get_formatter_config(self):
        formatter = self._config.get("formatters", {})
        if formatter is None:
            formatter = {}
        formatter_configs = formatter.get("standard", {})
        if formatter_configs is None:
            formatter_configs = {}
        formatter_configs["format"] = formatter_configs.get("format", STANDARD_FORMAT)
        formatter_configs["datefmt"] = formatter_configs.get("datefmt", STANDARD_DATEFMT)
        return formatter_configs

    def _get_file_handler_config(self):
        handler = self._config.get("handlers", {})
        if handler is None:
            handler = {}
        handler_configs = handler.get("file", {})
        if handler_configs is None:
            handler_configs = {}
        handler_configs["class"] = handler_configs.get("class", FILE_CLASS)
        handler_configs["level"] = handler_configs.get("level", FILE_LEVEL)
        handler_configs["formatter"] = handler_configs.get("formatter", FILE_FORMATTER)
        handler_configs["filename"] = handler_configs.get("filename", FILE_FILENAME)
        handler_configs["maxBytes"] = handler_configs.get("maxBytes", FILE_MAXBYTES)
        handler_configs["backupCount"] = handler_configs.get("backupCount", FILE_BACKUP_COUNT)
        handler_configs["encoding"] = handler_configs.get("encoding", FILE_ENCODING)
        return handler_configs

    def _get_console_handler_config(self):
        handlers = self._config.get("handlers", {})
        if handlers is None:
            handlers = {}
        console_configs = handlers.get("console", {})
        if console_configs is None:
            console_configs = {}
        console_configs["class"] = console_configs.get("class", CONSOLE_CLASS)
        console_configs["level"] = console_configs.get("level", CONSOLE_LEVEL)
        console_configs["formatter"] = console_configs.get("formatter", CONSOLE_FORMATTER)
        console_configs["stream"] = console_configs.get("stream", CONSOLE_STREAM)
        return console_configs

    def _get_body_handler_config(self):
        handler = self._config.get("handlers", {})
        if handler is None:
            handler = {}
        body_configs = handler.get("body", {})
        if body_configs is None:
            body_configs = {}
        body_configs["class"] = body_configs.get("class", FILE_CLASS)
        body_configs["level"] = body_configs.get("level", FILE_LEVEL)
        body_configs["formatter"] = body_configs.get("formatter", FILE_FORMATTER)
        body_configs["filename"] = body_configs.get("filename", BODY_FILENAME)
        body_configs["maxBytes"] = body_configs.get("maxBytes", BODY_MAXBYTES)
        body_configs["backupCount"] = body_configs.get("backupCount", BODY_BACKUP_COUNT)
        body_configs["encoding"] = body_configs.get("encoding", FILE_ENCODING)
        return body_configs

    def _get_logger_config(self, logger_name, default_handlers):
        loggers = self._config.get("loggers", {})
        if loggers is None:
            loggers = {}
        logger_configs = loggers.get(logger_name, {})
        if logger_configs is None:
            logger_configs = {}
        logger_configs["level"] = logger_configs.get("level", LOGGER_LEVEL)
        logger_configs["handlers"] = logger_configs.get("handlers", default_handlers)
        return logger_configs


class LayoutDesignConfigLoader(config.BaseConfig):
    """Configuration file loading class."""

    def __init__(self, package, layout_design_config_file, log_config_file):
        """Initialization process.

        Args:
            package (str): package name
            layout_design_file_name (str): layout design file name
            log_file_name (str): log file name

        Raises:
            Exception: If the layout design configuration file is invalid or missing required fields.
        """
        try:
            super().__init__(package, layout_design_config_file)
            validate(self._config, layout_design_config)
        except Exception as e:
            raise Exception("E20004: " + ErrMsg.E20004.format(layout_design_config_file) + " " + str(e))

        self.layout_design_config_file = layout_design_config_file

        self.layout_design_configs = self._get_layout_design_config()
        self.policy_manager_configs = self._get_policy_manager_config()
        self.configuration_manager_configs = self._get_configuration_manager_config()
        self.plugin_configs = self._get_plugin_config()
        self.server_connection_configs = self._get_server_connection_config()

        self.log_configs = LogConfigLoader(package, log_config_file).log_configs

    def _get_layout_design_config(self):
        layout_design_configs = self._config.get("layout_design")
        layout_design_configs["host"] = layout_design_configs.get("host")
        if layout_design_configs["host"] == "":
            raise Exception("E20004: " + ErrMsg.E20004.format(self.layout_design_config_file))
        layout_design_configs["port"] = layout_design_configs.get("port")
        return layout_design_configs

    def _get_policy_manager_config(self):
        policy_manager_configs = self._config.get("policy_manager")
        policy_manager_configs["uri"] = policy_manager_configs.get("uri")
        if policy_manager_configs["uri"] == "":
            raise Exception("E20004: " + ErrMsg.E20004.format(self.layout_design_config_file))
        policy_manager_configs["timeout"] = policy_manager_configs.get("timeout", API_TIMEOUT_DEFAULT)
        if policy_manager_configs["timeout"] == 0:
            policy_manager_configs["timeout"] = None
        return policy_manager_configs

    def _get_configuration_manager_config(self):
        configuration_manager_configs = self._config.get("configuration_manager")
        configuration_manager_configs["uri"] = configuration_manager_configs.get("uri")
        if configuration_manager_configs["uri"] == "":
            raise Exception("E20004: " + ErrMsg.E20004.format(self.layout_design_config_file))
        configuration_manager_configs["timeout"] = configuration_manager_configs.get("timeout", API_TIMEOUT_DEFAULT)
        if configuration_manager_configs["timeout"] == 0:
            configuration_manager_configs["timeout"] = None
        return configuration_manager_configs

    def _get_plugin_config(self):
        plugin_configs = self._config.get("plugin")
        plugin_configs["default"] = plugin_configs.get("default")
        if plugin_configs["default"] == "":
            raise Exception("E20004: " + ErrMsg.E20004.format(self.layout_design_config_file))
        return plugin_configs

    def _get_server_connection_config(self):
        server_connection = self._config.get("server_connection", {})
        if server_connection is None:
            server_connection = {}
        server_connection_configs = server_connection.get("retry", {})
        if server_connection_configs is None:
            server_connection_configs = {}
        server_connection_configs["interval"] = server_connection_configs.get("interval", RETRY_INTERVAL_DEFAULT)
        server_connection_configs["max_count"] = server_connection_configs.get("max_count", RETRY_MAX_COUNT_DEFAULT)
        return server_connection_configs
