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
from common.base import BaseDesignEnginePlugin


class TestBase:

    BaseDesignEnginePlugin.__abstractmethods__ = set()

    def test_base(self):
        test_class = BaseDesignEnginePlugin()
        name = test_class.design_engine
        params = test_class.request_params
        result_request = test_class.request_design("test")
        result_get_design = test_class.get_design("1234abcd")
        result_get_all_design = test_class.get_all_design(["design"], 100, 1, None, "asc", ["COMPLETED"])
        result_cancel_design = test_class.cancel_design("1234abcd")
        result_delete_design = test_class.delete_design("1234abcd")
        assert name is None
        assert params is None
        assert result_request is None
        assert result_get_design is None
        assert result_get_all_design is None
        assert result_cancel_design is None
        assert result_delete_design is None
