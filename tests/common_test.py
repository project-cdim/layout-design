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


def run_dir(file=""):
    """return file path to "layoutdesign" directory

    Args:
        file (string): file name
    Returns:
        string: file path to "layoutdesign" directory
    """

    if file == "":
        return os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir))
    else:
        return os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)) + "/" + file


def tests_dir(file=""):
    """return file path to "tests" directory

    Args:
        file (string): file name
    Returns:
        string: file path to "tests" directory
    """

    if file == "":
        return os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)) + "/tests"
    else:
        return os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)) + "/tests/" + file
