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
"""Plugin Base Class"""

from abc import ABC, abstractmethod


class BaseDesignEnginePlugin(ABC):
    """Base Plugin class"""

    def __init__(self) -> None:
        pass

    @property
    @abstractmethod
    def design_engine(self):
        pass

    @property
    @abstractmethod
    def request_params(self):
        pass

    @abstractmethod
    def request_design(self, args):
        pass

    @abstractmethod
    def get_design(self, design_id):
        pass

    @abstractmethod
    def get_all_design(self, fields, limit, offset, sort_by, order_by, status):
        pass

    @abstractmethod
    def cancel_design(self, design_id):
        pass

    @abstractmethod
    def delete_design(self, design_id):
        pass
