# Adapted from LibreLane
#
# Copyright 2025 LibreLane Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
{
  lib,
  buildPythonPackage,
  pybind11,
  pytestCheckHook,
  setuptools,
  fetchPypi,
  version ? "0.70.0",
  sha256 ? "sha256-QdeH1noxqaFZ12sV+A+XntLzVzqIR9/B5h4uZUiEGE0=",
}:
buildPythonPackage {
  pname = "lln-libparse";
  inherit version;

  pyproject = true;
  build-system = [ setuptools ];

  src = fetchPypi {
    pname = "lln_libparse";
    inherit version;
    inherit sha256;
  };

  buildInputs = [
    pybind11
  ];

  pythonImportsCheck = ["libparse"];

  doCheck = false;
}
