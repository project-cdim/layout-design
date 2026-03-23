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
"""CLI related package tests"""

import sys

import pytest

from src.common.cli import AbstractBaseCommandLine


class DummyCommandLine(AbstractBaseCommandLine):
    """Dummy class for testing AbstractBaseCommandLine"""

    def _add_arguments(self):
        """Define arguments"""
        self.parser.add_argument("-d", "--dummy", type=str, help="Dummy argument")

    def run(self, dummy):
        """Main process of the command

        Args:
            arg (Any): System argument

        Returns:
            str: Returns the content of the dummy option
        """
        return dummy


class TestAbstractBaseCommandLine:
    """Tests for the abstract class used in command line interfaces"""

    @pytest.mark.parametrize(
        "arg_name, arg_val",
        [
            ("-d", "dummy_value1"),
            ("--dummy", "dummy_value2"),
        ],
    )
    def test_can_run_with_specified_arguments(self, arg_name, arg_val):
        """Ensure it can run with specified arguments"""
        # arrange
        # Mock the arguments (sys.argv) (insert a dummy string in the first position as it contains the executed file name)
        sys.argv = [
            "DummyCommandLine.py",
            arg_name,
            arg_val,
        ]

        # act
        dummy_commandline = DummyCommandLine("Dummy command line interface")
        args = dummy_commandline.get_args()
        result = dummy_commandline.run(args.dummy)

        # assert
        assert result == arg_val
