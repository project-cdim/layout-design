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
import shutil

import pytest

from tests import common_test

CONFIG_FILE = "src/config/layoutdesign_config.yaml"
LOG_CONFIG_FILE = "src/config/layoutdesign_log_config.yaml"


@pytest.fixture()
def config_file_backup():
    # backup
    shutil.copy2(common_test.run_dir(CONFIG_FILE), common_test.run_dir(CONFIG_FILE + ".backup"))
    shutil.copy2(common_test.run_dir(LOG_CONFIG_FILE), common_test.run_dir(LOG_CONFIG_FILE + ".backup"))

    yield

    # restore from backup
    shutil.move(common_test.run_dir(CONFIG_FILE + ".backup"), common_test.run_dir(CONFIG_FILE))
    shutil.move(common_test.run_dir(LOG_CONFIG_FILE + ".backup"), common_test.run_dir(LOG_CONFIG_FILE))
