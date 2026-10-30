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
from copy import deepcopy

import pytest
from jsonschema import validate

from common.schemas.colocateGroups_schema import colocateGroups as colocateGroups_schema
from common.schemas.services_schema import services as services_schema
from common.schemas.serviceSetRequestResources_schema import (
    serviceSetRequestResources as serviceSetRequestResources_schema,
)
from tests import common_test

os.chdir(common_test.run_dir())

services_sample = [
    {
        "id": "string",
        "name": "string",
        "description": "string",
        "owner": "string",
        "instances": [
            {
                "serviceInstanceID": "string",
                "requestInstanceID": "string",
                "status": "RUNNING",
                "nodeID": "string",
            }
        ],
    }
]

serviceSetRequestResources_sample = [
    {
        "id": "string",
        "serviceSetID": "string",
        "serviceSetName": "string",
        "serviceRequestResources": [
            {
                "id": "string",
                "serviceID": "string",
                "serviceName": "string",
                "colocateDenyGroupIDs": ["string"],
                "colocateRequireInstancesGroupIDs": ["string"],
                "shareServiceSet": True,
                "shareService": True,
                "colocateAllowInstancesGroupIDs": ["string"],
                "resource": {
                    "operatingSystem": "string",
                    "instances": [
                        {
                            "serviceInstanceID": "string",
                            "requestInstanceID": "string",
                            "redundant": True,
                            "changed": True,
                            "cpu": {
                                "architecture": "string",
                                "coreNumber": 0,
                                "operatingSpeedMHz": 0,
                            },
                            "memory": {"size": 0, "operatingSpeedMHz": 0},
                            "storage": {"size": 0, "capableSpeedGbs": 0},
                            "gpu": [
                                {
                                    "architecture": "string",
                                    "coreNumber": 0,
                                    "operatingSpeedMHz": 0,
                                    "memorySize": 0,
                                    "deviceCount": 0,
                                },
                            ],
                            "fpga": {"architecture": "string"},
                            "networkInterface": {"bitRate": 0},
                            "graphicController": {"architecture": "string"},
                            "virtualMedia": {"architecture": "string"},
                            "accelerator": {"architecture": "string"},
                            "dsp": {"architecture": "string"},
                        },
                    ],
                },
            },
        ],
    },
]

colocateGroups_sample = {
    "denyGroups": [{"id": "string", "name": "string", "serviceIDs": ["string"]}],
    "requireGroups": [
        {
            "instancesGroupID": "string",
            "id": "string",
            "name": "string",
            "requires": [{"instances": [{"serviceID": "stringa", "requestInstanceID": "string"}]}],
        }
    ],
    "allowGroups": [
        {
            "instancesGroupID": "string",
            "id": "string",
            "name": "string",
            "allows": [{"instances": [{"serviceID": "stringa", "requestInstanceID": "string"}]}],
        }
    ],
}


class TestSchema:
    def test_services_validate_normal_case(self):
        try:
            validate(services_sample, services_schema)
        except Exception:
            # check Exception is not raised
            assert False

    @pytest.mark.parametrize(
        "key1, key2, data",
        [
            ("instances", "status", "READY"),
            ("instances", "status", "DEPLOYING"),
            ("instances", "status", "RUNNING"),
            ("instances", "status", "STOPPED"),
        ],
    )
    def test_services_validate_normal_case_status(self, key1, key2, data):
        instances_0 = services_sample[0]["instances"][0].copy()
        test_services_0 = services_sample[0].copy()
        test_services = [test_services_0]
        test_services[0]["instances"] = [instances_0]
        test_services[0][key1][0][key2] = data
        try:
            validate(test_services, services_schema)
        except Exception:
            # check Exception is not raised
            assert False

    @pytest.mark.parametrize(
        "key, data",
        [
            ("id", 1),
            ("name", 1),
            ("description", 1),
            ("owner", 1),
        ],
    )
    def test_services_validate_error_cases_1(self, key, data):
        test_services_0 = services_sample[0].copy()
        test_services = [test_services_0]
        test_services[0][key] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_services, services_schema)

    @pytest.mark.parametrize(
        "key1, key2, data",
        [
            ("instances", "serviceInstanceID", 1),
            ("instances", "requestInstanceID", 1),
            ("instances", "status", 1),
            ("instances", "status", "INVALID_STATUS"),
            ("instances", "nodeID", 1),
        ],
    )
    def test_services_validate_error_cases_2(self, key1, key2, data):
        instances_0 = services_sample[0]["instances"][0].copy()
        test_services_0 = services_sample[0].copy()
        test_services = [test_services_0]
        test_services[0]["instances"] = [instances_0]
        test_services[0][key1][0][key2] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_services, services_schema)

    def test_serviceSetRequestResources_validate_normal_case(self):
        try:
            validate(serviceSetRequestResources_sample, serviceSetRequestResources_schema)
        except Exception:
            # check Exception is not raised
            assert False

    @pytest.mark.parametrize(
        "key, data",
        [
            ("serviceSetID", 1),
            ("serviceSetName", 1),
            ("id", 1),
        ],
    )
    def test_serviceSetRequestResources_validate_error_cases_1(self, key, data):
        test_serviceSetRequestResources_0 = serviceSetRequestResources_sample[0].copy()
        test_serviceSetRequestResources = [test_serviceSetRequestResources_0]
        test_serviceSetRequestResources[0][key] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_serviceSetRequestResources, serviceSetRequestResources_schema)

    @pytest.mark.parametrize(
        "key0, key1, data",
        [
            ("serviceRequestResources", "serviceID", 1),
            ("serviceRequestResources", "serviceName", 1),
            ("serviceRequestResources", "id", 1),
            ("serviceRequestResources", "colocateDenyGroupIDs", 1),
            ("serviceRequestResources", "colocateRequireInstancesGroupIDs", 1),
            ("serviceRequestResources", "shareServiceSet", 1),
            ("serviceRequestResources", "shareService", 1),
            ("serviceRequestResources", "colocateAllowInstancesGroupIDs", 1),
        ],
    )
    def test_serviceSetRequestResources_validate_error_cases_2(self, key0, key1, data):
        test_serviceSetRequestResources_0 = serviceSetRequestResources_sample[0].copy()
        test_serviceSetRequestResources = [test_serviceSetRequestResources_0]
        test_serviceSetRequestResources[0][key0][0][key1] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_serviceSetRequestResources, serviceSetRequestResources_schema)

    @pytest.mark.parametrize(
        "key0, key1, key2, data",
        [
            ("serviceRequestResources", "resource", "operatingSystem", 1),
        ],
    )
    def test_serviceSetRequestResources_validate_error_cases_3(self, key0, key1, key2, data):
        resource = serviceSetRequestResources_sample[0][key0][0]["resource"].copy()
        test_serviceSetRequestResources_0 = serviceSetRequestResources_sample[0].copy()
        test_serviceSetRequestResources = [test_serviceSetRequestResources_0]
        test_serviceSetRequestResources[0][key0][0]["resource"] = resource
        test_serviceSetRequestResources[0][key0][0][key1][key2] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_serviceSetRequestResources, serviceSetRequestResources_schema)

    @pytest.mark.parametrize(
        "key0, key1, key2, key3, data",
        [
            ("serviceRequestResources", "resource", "instances", "serviceInstanceID", 1),
            ("serviceRequestResources", "resource", "instances", "requestInstanceID", 1),
            ("serviceRequestResources", "resource", "instances", "redundant", 1),
            ("serviceRequestResources", "resource", "instances", "changed", 1),
        ],
    )
    def test_serviceSetRequestResources_validate_error_cases_4(self, key0, key1, key2, key3, data):
        instances_0 = serviceSetRequestResources_sample[0][key0][0]["resource"]["instances"][0].copy()
        resource = serviceSetRequestResources_sample[0][key0][0]["resource"].copy()
        test_serviceSetRequestResources_0 = serviceSetRequestResources_sample[0].copy()
        test_serviceSetRequestResources = [test_serviceSetRequestResources_0]
        test_serviceSetRequestResources[0][key0][0]["resource"] = resource
        test_serviceSetRequestResources[0][key0][0]["resource"]["instances"] = [instances_0]
        test_serviceSetRequestResources[0][key0][0][key1][key2][0][key3] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_serviceSetRequestResources, serviceSetRequestResources_schema)

    @pytest.mark.parametrize(
        "key0, key1, key2, key3, key4, data",
        [
            ("serviceRequestResources", "resource", "instances", "cpu", "architecture", 1),
            ("serviceRequestResources", "resource", "instances", "cpu", "coreNumber", "a"),
            ("serviceRequestResources", "resource", "instances", "cpu", "operatingSpeedMHz", "a"),
            ("serviceRequestResources", "resource", "instances", "memory", "size", "a"),
            ("serviceRequestResources", "resource", "instances", "memory", "operatingSpeedMHz", "a"),
            ("serviceRequestResources", "resource", "instances", "storage", "size", "a"),
            ("serviceRequestResources", "resource", "instances", "storage", "capableSpeedGbs", "a"),
            ("serviceRequestResources", "resource", "instances", "fpga", "architecture", 1),
            ("serviceRequestResources", "resource", "instances", "networkInterface", "bitRate", "a"),
            ("serviceRequestResources", "resource", "instances", "graphicController", "architecture", 1),
            ("serviceRequestResources", "resource", "instances", "virtualMedia", "architecture", 1),
            ("serviceRequestResources", "resource", "instances", "accelerator", "architecture", 1),
            ("serviceRequestResources", "resource", "instances", "dsp", "architecture", 1),
        ],
    )
    def test_serviceSetRequestResources_validate_error_cases_5(self, key0, key1, key2, key3, key4, data):
        key3_copy = serviceSetRequestResources_sample[0][key0][0][key1][key2][0][key3].copy()
        instances_0 = serviceSetRequestResources_sample[0][key0][0][key1][key2][0].copy()
        resource = serviceSetRequestResources_sample[0][key0][0][key1].copy()
        test_serviceSetRequestResources_0 = serviceSetRequestResources_sample[0].copy()
        test_serviceSetRequestResources = [test_serviceSetRequestResources_0]
        test_serviceSetRequestResources[0][key0][0][key1] = resource
        test_serviceSetRequestResources[0][key0][0][key1][key2] = [instances_0]
        test_serviceSetRequestResources[0][key0][0][key1][key2][0][key3] = key3_copy
        test_serviceSetRequestResources[0][key0][0][key1][key2][0][key3][key4] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_serviceSetRequestResources, serviceSetRequestResources_schema)

    @pytest.mark.parametrize(
        "key0, key1, key2, key3, key4, data",
        [
            ("serviceRequestResources", "resource", "instances", "gpu", "architecture", 1),
            ("serviceRequestResources", "resource", "instances", "gpu", "coreNumber", "a"),
            ("serviceRequestResources", "resource", "instances", "gpu", "operatingSpeedMHz", "a"),
            ("serviceRequestResources", "resource", "instances", "gpu", "memorySize", "a"),
            ("serviceRequestResources", "resource", "instances", "gpu", "deviceCount", "a"),
        ],
    )
    def test_serviceSetRequestResources_validate_error_cases_6(self, key0, key1, key2, key3, key4, data):
        key3_copy = serviceSetRequestResources_sample[0][key0][0][key1][key2][0][key3].copy()
        instances_0 = serviceSetRequestResources_sample[0][key0][0][key1][key2][0].copy()
        resource = serviceSetRequestResources_sample[0][key0][0][key1].copy()
        test_serviceSetRequestResources_0 = serviceSetRequestResources_sample[0].copy()
        test_serviceSetRequestResources = [test_serviceSetRequestResources_0]
        test_serviceSetRequestResources[0][key0][0][key1] = resource
        test_serviceSetRequestResources[0][key0][0][key1][key2] = [instances_0]
        test_serviceSetRequestResources[0][key0][0][key1][key2][0][key3] = key3_copy
        test_serviceSetRequestResources[0][key0][0][key1][key2][0][key3][0][key4] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_serviceSetRequestResources, serviceSetRequestResources_schema)

    def test_colocateGroups_validate_normal_case(self):
        try:
            validate(colocateGroups_sample, colocateGroups_schema)
        except Exception:
            # check Exception is not raised
            assert False

    @pytest.mark.parametrize(
        "key, data",
        [
            ("denyGroups", 1),
            ("requireGroups", 1),
            ("allowGroups", 1),
        ],
    )
    def test_colocateGroups_validate_error_cases_1(self, key, data):
        test_colocateGroups = deepcopy(colocateGroups_sample)
        test_colocateGroups[key] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_colocateGroups, colocateGroups_schema)

    @pytest.mark.parametrize(
        "key0, key1, data",
        [
            ("denyGroups", "id", 1),
            ("denyGroups", "name", 1),
            ("denyGroups", "serviceIDs", "a"),
            ("requireGroups", "instancesGroupID", 1),
            ("requireGroups", "id", 1),
            ("requireGroups", "name", 1),
            ("requireGroups", "requires", 1),
            ("allowGroups", "instancesGroupID", 1),
            ("allowGroups", "id", 1),
            ("allowGroups", "name", 1),
            ("allowGroups", "allows", 1),
        ],
    )
    def test_colocateGroups_validate_error_cases_2(self, key0, key1, data):
        test_colocateGroups = deepcopy(colocateGroups_sample)
        test_colocateGroups[key0][0][key1] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_colocateGroups, colocateGroups_schema)

    @pytest.mark.parametrize(
        "key0, key1, key2, data",
        [
            ("requireGroups", "requires", "instances", 1),
            ("allowGroups", "allows", "instances", 1),
        ],
    )
    def test_colocateGroups_validate_error_cases_3(self, key0, key1, key2, data):
        test_colocateGroups = deepcopy(colocateGroups_sample)
        test_colocateGroups[key0][0][key1][0][key2] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_colocateGroups, colocateGroups_schema)

    @pytest.mark.parametrize(
        "key0, key1, key2, key3, data",
        [
            ("requireGroups", "requires", "instances", "serviceID", 1),
            ("requireGroups", "requires", "instances", "requestInstanceID", 1),
            ("allowGroups", "allows", "instances", "serviceID", 1),
            ("allowGroups", "allows", "instances", "requestInstanceID", 1),
        ],
    )
    def test_colocateGroups_validate_error_cases_4(self, key0, key1, key2, key3, data):
        test_colocateGroups = deepcopy(colocateGroups_sample)
        test_colocateGroups[key0][0][key1][0][key2][0][key3] = data

        # check Exception is raised by checking schema
        with pytest.raises(Exception):
            validate(test_colocateGroups, colocateGroups_schema)
