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
import os
import shutil

import pytest

from common.config_loader import LayoutDesignConfigLoader as ConfigLoader
from common.config_loader import LogConfigLoader
from tests import common_test

CONFIG_FILE = "src/config/layoutdesign_config.yaml"
LOG_CONFIG_FILE = "src/config/layoutdesign_log_config.yaml"
CONFIG_FILE_NAME = "layoutdesign_config.yaml"
LOG_CONFIG_FILE_NAME = "layoutdesign_log_config.yaml"

os.chdir(common_test.run_dir())


class TestConfigLoader:
    def test_init_normal_case_specified_default_value(self, config_file_backup):
        # in case default value is set
        # replace layoutdesign_config.yaml with dummy config file
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)

        configs = ConfigLoader(
            package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
        )

        assert configs.log_configs["version"] == 1
        assert configs.log_configs["formatters"]["standard"]["format"] == "%(asctime)s %(levelname)s %(message)s"
        assert configs.log_configs["formatters"]["standard"]["datefmt"] == "%Y/%m/%d %H:%M:%S.%f"
        assert configs.log_configs["handlers"]["file"]["class"] == "logging.handlers.RotatingFileHandler"
        assert configs.log_configs["handlers"]["file"]["level"] == "INFO"
        assert configs.log_configs["handlers"]["file"]["formatter"] == "standard"
        assert configs.log_configs["handlers"]["file"]["filename"] == "./app_layout_design.log"
        assert configs.log_configs["handlers"]["file"]["maxBytes"] == 300000000
        assert configs.log_configs["handlers"]["file"]["backupCount"] == 12
        assert configs.log_configs["handlers"]["file"]["encoding"] == "utf-8"
        assert configs.log_configs["handlers"]["console"]["class"] == "logging.StreamHandler"
        assert configs.log_configs["handlers"]["console"]["level"] == "INFO"
        assert configs.log_configs["handlers"]["console"]["formatter"] == "standard"
        assert configs.log_configs["handlers"]["console"]["stream"] == "ext://sys.stdout"
        assert configs.log_configs["handlers"]["body"]["class"] == "logging.handlers.RotatingFileHandler"
        assert configs.log_configs["handlers"]["body"]["level"] == "INFO"
        assert configs.log_configs["handlers"]["body"]["formatter"] == "standard"
        assert configs.log_configs["handlers"]["body"]["filename"] == "./app_layout_design_body.log"
        assert configs.log_configs["handlers"]["body"]["maxBytes"] == 300000000
        assert configs.log_configs["handlers"]["body"]["backupCount"] == 12
        assert configs.log_configs["handlers"]["body"]["encoding"] == "utf-8"

        assert configs.log_configs["loggers"]["layout_design"]["level"] == "INFO"
        assert configs.log_configs["loggers"]["layout_design"]["handlers"] == ["file"]
        assert configs.log_configs["loggers"]["layout_design_body"]["level"] == "INFO"
        assert configs.log_configs["loggers"]["layout_design_body"]["handlers"] == ["body"]

        assert configs.layout_design_configs["host"] == "0.0.0.0"
        assert configs.layout_design_configs["port"] == 8000
        assert configs.policy_manager_configs["uri"] == "http://localhost:8002/cdim/api/v1"
        assert configs.policy_manager_configs["timeout"] == 60
        assert configs.configuration_manager_configs["uri"] == "http://localhost:8003/cdim/api/v1"
        assert configs.configuration_manager_configs["timeout"] == 60
        assert configs.server_connection_configs["interval"] == 2
        assert configs.server_connection_configs["max_count"] == 4
        assert configs.plugin_configs["default"] == "sample_design_engine"

    def test_init_normal_case_specified_not_default_value(self, config_file_backup):
        # in case non-default value is set
        # replace layoutdesign_config.yaml with dummy config file
        shutil.copy2(common_test.tests_dir("config/config_normal_02.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal_02.yaml"), LOG_CONFIG_FILE)
        try:
            configs = ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )
            assert True
        except Exception:
            # check Exception is not raised
            assert False

        assert configs.log_configs["version"] == 2
        assert configs.log_configs["formatters"]["standard"]["format"] == "%(asctime)s %(levelname)s"
        assert configs.log_configs["formatters"]["standard"]["datefmt"] == "%Y/%m/%d"
        assert configs.log_configs["handlers"]["file"]["class"] == "logging.StreamHandler"
        assert configs.log_configs["handlers"]["file"]["level"] == "DEBUG"
        assert configs.log_configs["handlers"]["file"]["formatter"] == "stand"
        assert configs.log_configs["handlers"]["file"]["filename"] == "./layout_design.log"
        assert configs.log_configs["handlers"]["file"]["maxBytes"] == 300000001
        assert configs.log_configs["handlers"]["file"]["backupCount"] == 10
        assert configs.log_configs["handlers"]["file"]["encoding"] == "aaa"
        assert configs.log_configs["handlers"]["console"]["class"] == "logging.handlers.RotatingFileHandler"
        assert configs.log_configs["handlers"]["console"]["level"] == "DEBUG"
        assert configs.log_configs["handlers"]["console"]["formatter"] == "stand"
        assert configs.log_configs["handlers"]["console"]["stream"] == "aaa"
        assert configs.log_configs["handlers"]["body"]["class"] == "logging.StreamHandler"
        assert configs.log_configs["handlers"]["body"]["level"] == "DEBUG"
        assert configs.log_configs["handlers"]["body"]["formatter"] == "stand"
        assert configs.log_configs["handlers"]["body"]["filename"] == "./layout_design_body.log"
        assert configs.log_configs["handlers"]["body"]["maxBytes"] == 300000001
        assert configs.log_configs["handlers"]["body"]["backupCount"] == 10
        assert configs.log_configs["handlers"]["body"]["encoding"] == "aaa"

        assert configs.log_configs["loggers"]["layout_design"]["level"] == "DEBUG"
        assert configs.log_configs["loggers"]["layout_design"]["handlers"] == ["console"]
        assert configs.log_configs["loggers"]["layout_design_body"]["level"] == "DEBUG"
        assert configs.log_configs["loggers"]["layout_design_body"]["handlers"] == ["console"]

        assert configs.layout_design_configs["host"] == "0.0.0.1"
        assert configs.layout_design_configs["port"] == 18000
        assert configs.policy_manager_configs["uri"] == "http://127.0.0.1:18002/cdim/api/v1"
        assert configs.policy_manager_configs["timeout"] == 32
        assert configs.configuration_manager_configs["uri"] == "http://127.0.0.1:18003/cdim/api/v1"
        assert configs.configuration_manager_configs["timeout"] == 32
        assert configs.server_connection_configs["interval"] == 5
        assert configs.server_connection_configs["max_count"] == 10
        assert configs.plugin_configs["default"] == "test_engine"

    def test_init_normal_case_only_specified_required_parameter(self, config_file_backup):
        # in case optional parameter is not set
        # replace layoutdesign_config.yaml with dummy config file
        shutil.copy2(common_test.tests_dir("config/config_normal_03.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal_03.yaml"), LOG_CONFIG_FILE)
        try:
            configs = ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )
            assert True
        except Exception:
            # check Exception is not raised
            assert False

        # check default value is set to optional parameter
        assert configs.log_configs["version"] == 1
        assert configs.log_configs["formatters"]["standard"]["format"] == "%(asctime)s %(levelname)s %(message)s"
        assert configs.log_configs["formatters"]["standard"]["datefmt"] == "%Y/%m/%d %H:%M:%S.%f"
        assert configs.log_configs["handlers"]["file"]["class"] == "logging.handlers.RotatingFileHandler"
        assert configs.log_configs["handlers"]["file"]["level"] == "INFO"
        assert configs.log_configs["handlers"]["file"]["formatter"] == "standard"
        assert configs.log_configs["handlers"]["file"]["filename"] == "./app_layout_design.log"  # not default value
        assert configs.log_configs["handlers"]["file"]["maxBytes"] == 300000000
        assert configs.log_configs["handlers"]["file"]["backupCount"] == 12
        assert configs.log_configs["handlers"]["file"]["encoding"] == "utf-8"
        assert configs.log_configs["handlers"]["console"]["class"] == "logging.StreamHandler"
        assert configs.log_configs["handlers"]["console"]["level"] == "INFO"
        assert configs.log_configs["handlers"]["console"]["formatter"] == "standard"
        assert configs.log_configs["handlers"]["console"]["stream"] == "ext://sys.stdout"
        assert configs.log_configs["handlers"]["body"]["class"] == "logging.handlers.RotatingFileHandler"
        assert configs.log_configs["handlers"]["body"]["level"] == "INFO"
        assert configs.log_configs["handlers"]["body"]["formatter"] == "standard"
        assert configs.log_configs["handlers"]["body"]["filename"] == "./app_layout_design_body.log"  # not default
        assert configs.log_configs["handlers"]["body"]["maxBytes"] == 300000000
        assert configs.log_configs["handlers"]["body"]["backupCount"] == 12
        assert configs.log_configs["handlers"]["body"]["encoding"] == "utf-8"

        assert configs.log_configs["loggers"]["layout_design"]["level"] == "INFO"
        assert configs.log_configs["loggers"]["layout_design"]["handlers"] == ["file"]
        assert configs.log_configs["loggers"]["layout_design_body"]["level"] == "INFO"
        assert configs.log_configs["loggers"]["layout_design_body"]["handlers"] == ["body"]

        assert configs.layout_design_configs["host"] == "0.0.0.0"
        assert configs.layout_design_configs["port"] == 8000
        assert configs.policy_manager_configs["uri"] == "http://localhost:8002/cdim/api/v1"
        assert configs.policy_manager_configs["timeout"] == 60
        assert configs.configuration_manager_configs["uri"] == "http://localhost:8003/cdim/api/v1"
        assert configs.configuration_manager_configs["timeout"] == 60
        assert configs.server_connection_configs["interval"] == 2
        assert configs.server_connection_configs["max_count"] == 4
        assert configs.plugin_configs["default"] == "sample_design_engine"

    def test_init_normal_case_minimum_value(self, config_file_backup):
        # Testing the behavior when the setting value reaches its lower limit
        # replace layoutdesign_config.yaml with dummy config file
        shutil.copy2(common_test.tests_dir("config/config_normal_04.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        try:
            configs = ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )
            assert True
        except Exception:
            # check Exception is not raised
            assert False

        assert configs.server_connection_configs["interval"] == 0
        assert configs.server_connection_configs["max_count"] == 0

    def test_init_normal_case_maximum_value(self, config_file_backup):
        # Testing the behavior when the setting value reaches its upper limit
        # replace layoutdesign_config.yaml with dummy config file
        shutil.copy2(common_test.tests_dir("config/config_normal_05.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        try:
            configs = ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )
            assert True
        except Exception:
            # check Exception is not raised
            assert False

        assert configs.server_connection_configs["interval"] == 60
        assert configs.server_connection_configs["max_count"] == 10

    def test_init_config_file_not_exist(self, config_file_backup):
        # in case config file does not exist
        # remove layoutdesign_config.yaml
        os.remove(CONFIG_FILE)

        try:
            ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )
            assert False
        except Exception as e:
            # check Exception is raised
            assert str(e).startswith(
                "E20004: Failed to load layoutdesign_config.yaml. [Errno 2] No such file or directory:"
            )

    def test_init_config_log_file_not_exist(self, config_file_backup):
        # in case config file does not exist
        # remove layoutdesign_log_config.yaml
        os.remove(LOG_CONFIG_FILE)

        try:
            ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )
            assert False
        except Exception as e:
            # check Exception is raised
            assert str(e).startswith(
                "E20004: Failed to load layoutdesign_log_config.yaml. [Errno 2] No such file or directory:"
            )

    @pytest.mark.parametrize(
        "conf_name",
        [
            ("config/config_mis_req_01.yaml"),  # in case layout_design does not exist
            ("config/config_mis_req_01_2.yaml"),  # in case layout_design.host does not exist
            ("config/config_mis_req_01_3.yaml"),  # in case layout_design.host is empty
            ("config/config_mis_req_01_4.yaml"),  # in case layout_design.host is other than string
            ("config/config_mis_req_02.yaml"),  # in case layout_design.port does not exist
            ("config/config_mis_req_02_2.yaml"),  # in case layout_design.port is -1
            ("config/config_mis_req_02_3.yaml"),  # in case layout_design.port is other than int
            ("config/config_mis_req_03.yaml"),  # in case policy_manager does not exist
            ("config/config_mis_req_03_2.yaml"),  # in case policy_manager.uri does not exist
            ("config/config_mis_req_03_3.yaml"),  # in case policy_manager.uri is empty
            ("config/config_mis_req_03_4.yaml"),  # in case policy_manager.uri is other than string
            ("config/config_mis_req_04_2.yaml"),  # in case policy_manager.timeout is -1
            ("config/config_mis_req_04_3.yaml"),  # in case policy_manager.timeout is other than int
            ("config/config_mis_req_05.yaml"),  # in case configuration_manager does not exist
            ("config/config_mis_req_05_2.yaml"),  # in case configuration_manager.uri does not exist
            ("config/config_mis_req_05_3.yaml"),  # in case configuration_manager.uri is empty
            ("config/config_mis_req_05_4.yaml"),  # in case configuration_manager.uri is other than string
            ("config/config_mis_req_06_2.yaml"),  # in case configuration_manager.timeout is -1
            ("config/config_mis_req_06_3.yaml"),  # in case configuration_manager.timeout is other than int
            ("config/config_mis_req_07.yaml"),  # in case configuration_manager.server_connection.retry.interval is -1
            ("config/config_mis_req_07_2.yaml"),  # in case configuration_manager.server_connection.retry.interval is 61
            (
                "config/config_mis_req_07_3.yaml"
            ),  # in case configuration_manager.server_connection.retry.interval is other than int
            ("config/config_mis_req_08.yaml"),  # in case configuration_manager.server_connection.retry.max_count is -1
            (
                "config/config_mis_req_08_2.yaml"
            ),  # in case configuration_manager.server_connection.retry.max_count is 11
            (
                "config/config_mis_req_08_3.yaml"
            ),  # in case configuration_manager.server_connection.retry.max_count is other than int
            ("config/config_mis_req_09.yaml"),  # in case plugin does not exist
            ("config/config_mis_req_09_2.yaml"),  # in case plugin.default does not exist
            ("config/config_mis_req_09_3.yaml"),  # in case plugin.default is empty
        ],
    )
    def test_init_invalid_parameter(self, config_file_backup, conf_name):
        print(conf_name)
        shutil.copy2(common_test.tests_dir(conf_name), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)

        with pytest.raises(Exception):
            ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )

    @pytest.mark.parametrize(
        "conf_name",
        [
            ("config/log_config_mis_1.yaml"),  # in case version does not exist
            ("config/log_config_mis_2.yaml"),  # in case version is other than int
            ("config/log_config_mis_3.yaml"),  # in case version is -1
            ("config/log_config_mis_4.yaml"),  # in case formatters.standard.format is other than string
            ("config/log_config_mis_5.yaml"),  # in case formatters.standard.datefmt is other than string
            ("config/log_config_mis_6.yaml"),  # in case handlers.file.class is other than string
            ("config/log_config_mis_6_2.yaml"),  # in case handlers.body.class is other than string
            ("config/log_config_mis_7.yaml"),  # in case handlers.file.level is other than string
            ("config/log_config_mis_7_2.yaml"),  # in case handlers.body.level is other than string
            ("config/log_config_mis_8.yaml"),  # in case handlers.file.formatter is other than string
            ("config/log_config_mis_8_2.yaml"),  # in case handlers.body.formatter is other than string
            ("config/log_config_mis_9.yaml"),  # in case handlers.file.filename is other than string
            ("config/log_config_mis_9_2.yaml"),  # in case handlers.body.filename is other than string
            ("config/log_config_mis_10.yaml"),  # in case handlers.file.backupCount is other than integer
            ("config/log_config_mis_10_2.yaml"),  # in case handlers.body.backupCount is other than integer
            ("config/log_config_mis_11.yaml"),  # in case handlers.file.backupCount is -1
            ("config/log_config_mis_11_2.yaml"),  # in case handlers.body.backupCount is -1
            ("config/log_config_mis_12.yaml"),  # in case handlers.file.maxBytes is other than integer
            ("config/log_config_mis_12_2.yaml"),  # in case handlers.body.maxBytes is other than integer
            ("config/log_config_mis_13.yaml"),  # in case handlers.file.maxBytes is -1
            ("config/log_config_mis_13_2.yaml"),  # in case handlers.body.maxBytes is -1
            ("config/log_config_mis_14.yaml"),  # in case handlers.file.encoding is other than string
            ("config/log_config_mis_14_2.yaml"),  # in case handlers.body.encoding is other than string
            ("config/log_config_mis_15.yaml"),  # in case handlers.console.class is other than string
            ("config/log_config_mis_16.yaml"),  # in case handlers.console.level is other than string
            ("config/log_config_mis_17.yaml"),  # in case handlers.console.formatter is other than string
            ("config/log_config_mis_18.yaml"),  # in case handlers.console.stream is other than string
            ("config/log_config_mis_19.yaml"),  # in case loggers.layout_design.level is other than string
            ("config/log_config_mis_19_2.yaml"),  # in case loggers.layout_design_body.level is other than string
            ("config/log_config_mis_20.yaml"),  # in case loggers.layout_design.handlers is other than array
            ("config/log_config_mis_20_2.yaml"),  # in case loggers.layout_design_body.handlers is other than array
            ("config/log_config_mis_21.yaml"),  # in case loggers.layout_design.handlers.items is other than string
            ("config/log_config_mis_21_2.yaml"),  # in case loggers.layout_design_body.handlers.items
        ],
    )
    def test_init_invalid_log_parameter(self, config_file_backup, conf_name):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir(conf_name), LOG_CONFIG_FILE)

        with pytest.raises(Exception):
            ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )

    @pytest.mark.parametrize(
        "conf_name",
        [
            ("config/log_config_normal_04.yaml"),  # in case formatters is null
            ("config/log_config_normal_05.yaml"),  # in case formatters.standard is null
            ("config/log_config_normal_08.yaml"),  # in case handlers.console is null
            ("config/log_config_normal_09.yaml"),  # in case loggers is null
            ("config/log_config_normal_10.yaml"),  # in case loggers.layout_design is null
            ("config/log_config_normal_10_2.yaml"),  # in case loggers.layout_design_body is null
        ],
    )
    def test_init_log_object_parameter_null(self, config_file_backup, conf_name):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir(conf_name), LOG_CONFIG_FILE)

        ConfigLoader(package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME)

    @pytest.mark.parametrize(
        "conf_name",
        [
            ("config/log_config_normal_06.yaml"),  # in case handlers is null
            ("config/log_config_normal_07.yaml"),  # in case handlers.file is null
            ("config/log_config_normal_07_2.yaml"),  # in case handlers.body is null
        ],
    )
    def test_init_log_handlers_null(self, config_file_backup, mocker, conf_name):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir(conf_name), LOG_CONFIG_FILE)

        original_isdir = os.path.isdir

        def mock_isdir(path):
            if path == "/var/log/cdim":
                return False
            return original_isdir(path)

        mocker.patch("os.path.isdir", side_effect=mock_isdir)

        with pytest.raises(Exception) as e:
            ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )

        assert (
            str(e.value)
            == "E20004: Failed to load layoutdesign_log_config.yaml. Directory not found at path: /var/log/cdim"
        )

    def test_get_file_handler_config(self):
        loader = LogConfigLoader.__new__(LogConfigLoader)

        # handlers is None
        loader._config = {"handlers": None}
        result = loader._get_file_handler_config()
        assert result["class"] == "logging.handlers.RotatingFileHandler"

    def test_get_file_handler_file_config(self):
        loader = LogConfigLoader.__new__(LogConfigLoader)

        # handlers.file is None
        loader._config = {"handlers": {"file": None}}
        result = loader._get_file_handler_config()
        assert result["class"] == "logging.handlers.RotatingFileHandler"

    def test_get_console_handler_config(self):
        loader = LogConfigLoader.__new__(LogConfigLoader)

        # handlers is None
        loader._config = {"handlers": None}
        result = loader._get_console_handler_config()
        assert result["class"] == "logging.StreamHandler"

    def test_get_body_handler_config(self):
        loader = LogConfigLoader.__new__(LogConfigLoader)

        # handlers is None
        loader._config = {"handlers": None}
        result = loader._get_body_handler_config()
        assert result["class"] == "logging.handlers.RotatingFileHandler"

    def test_get_body_handler_body_config(self):
        loader = LogConfigLoader.__new__(LogConfigLoader)

        # handlers.body is None
        loader._config = {"handlers": {"body": None}}
        result = loader._get_body_handler_config()
        assert result["class"] == "logging.handlers.RotatingFileHandler"

    @pytest.mark.parametrize(
        "conf_name",
        [
            ("config/config_normal_06.yaml"),  # in case server_connection is null
            ("config/config_normal_07.yaml"),  # in case server_connection.retry is null
        ],
    )
    def test_init_server_connection_parameter_null(self, config_file_backup, conf_name):
        shutil.copy2(common_test.tests_dir(conf_name), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)

        ConfigLoader(package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME)

    @pytest.mark.parametrize(
        "conf_name, p_time, c_time",
        [
            (
                "config/config_mis_req_04.yaml",
                None,
                60,
            ),  # in case policy_manager.timeout is 0
            (
                "config/config_mis_req_06.yaml",
                60,
                None,
            ),  # in case configuration_manager.timeout is 0
        ],
    )
    def test_init_special_parameter(self, config_file_backup, conf_name, p_time, c_time):
        print(conf_name)
        shutil.copy2(common_test.tests_dir(conf_name), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir("config/log_config_normal.yaml"), LOG_CONFIG_FILE)
        try:
            configs = ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )
        except Exception:
            # check Exception is not raised
            assert False

        assert configs.policy_manager_configs["timeout"] == p_time
        assert configs.configuration_manager_configs["timeout"] == c_time

    @pytest.mark.parametrize(
        "conf_name",
        [
            ("config/log_config_mis_22.yaml"),  # in case loggers.layout_design.handlers.items is null
            ("config/log_config_mis_22_2.yaml"),  # in case loggers.layout_design_body.handlers.items is null
        ],
    )
    def test_init_log_config_filename_empty(self, config_file_backup, conf_name):
        """Test raises Exception when log filename is empty."""
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir(conf_name), LOG_CONFIG_FILE)

        with pytest.raises(Exception) as e:
            ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )

        assert (
            str(e.value)
            == f"E20004: Failed to load layoutdesign_log_config.yaml. Log filename is empty or None. Please set a valid file path."
        )

    @pytest.mark.parametrize(
        "conf_name",
        [
            ("config/log_config_mis_23.yaml"),  # in case loggers.layout_design.handlers is null
            ("config/log_config_mis_23_2.yaml"),  # in case loggers.layout_design_body.handlers is null
        ],
    )
    def test_init_log_config_dir_not_found(self, config_file_backup, mocker, conf_name):
        shutil.copy2(common_test.tests_dir("config/config_normal.yaml"), CONFIG_FILE)
        shutil.copy2(common_test.tests_dir(conf_name), LOG_CONFIG_FILE)

        original_isdir = os.path.isdir

        def mock_isdir(path):
            if path == "/var/log/cdim":
                return False
            return original_isdir(path)

        mocker.patch("os.path.isdir", side_effect=mock_isdir)

        with pytest.raises(Exception) as e:
            ConfigLoader(
                package="config", layout_design_config_file=CONFIG_FILE_NAME, log_config_file=LOG_CONFIG_FILE_NAME
            )

        assert (
            str(e.value)
            == f"E20004: Failed to load layoutdesign_log_config.yaml. Directory not found at path: /var/log/cdim"
        )
