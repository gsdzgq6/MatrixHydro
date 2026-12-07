# -*- coding: utf-8 -*-
"""架构检查器自身的自动化测试。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import check_architecture  # noqa: E402


class ArchitectureCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        for folder in (
            "src/fortran/core",
            "src/fortran/model",
            "src/fortran/data",
            "src/fortran/physics",
            "src/fortran/runtime",
        ):
            (self.root / folder).mkdir(parents=True, exist_ok=True)
        (self.root / "tests").mkdir(exist_ok=True)
        self.config_path = self.root / "architecture-check-config.json"
        self.write_config()
        self.write_cmake()
        self.write_fortran_baseline()

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_config(self, target_partitions=None):
        targets = target_partitions or {
            "core": "foundation",
            "model": "domain_model",
            "data": "data",
            "physics": "physics",
            "runtime": "runtime",
            "hydro": "facade",
            "test_probe": "test",
        }
        config = {
            "schema_version": 1,
            "partitions": {
                "foundation": {"label": "基础与数值", "check": True, "depends_on": []},
                "domain_model": {"label": "领域模型与契约", "check": True, "depends_on": ["foundation"]},
                "data": {"label": "数据", "check": True, "depends_on": ["foundation", "domain_model"]},
                "physics": {"label": "物理模型", "check": True, "depends_on": ["foundation", "domain_model"]},
                "runtime": {"label": "运行与集成", "check": True, "depends_on": ["foundation", "domain_model", "data", "physics"]},
                "facade": {"label": "对外聚合入口", "check": True, "depends_on": ["runtime"]},
                "build_support": {"label": "构建基础设施", "check": False, "depends_on": []},
                "test": {"label": "测试", "check": True, "depends_on": ["foundation", "domain_model", "data", "physics", "runtime", "facade"]},
            },
            "fortran": {
                "scan_root": "src/fortran",
                "partition_dirs": {
                    "src/fortran/core": "foundation",
                    "src/fortran/model": "domain_model",
                    "src/fortran/data": "data",
                    "src/fortran/physics": "physics",
                    "src/fortran/runtime": "runtime",
                },
                "excluded_dirs": ["build", ".git"],
                "intrinsic_modules": ["iso_fortran_env", "iso_c_binding", "ieee_arithmetic"],
                "external_modules": [],
            },
            "cmake": {
                "scan_files": ["CMakeLists.txt", "src/fortran"],
                "target_partitions": targets,
                "required_targets": ["core", "model", "data", "physics", "runtime", "hydro"],
                "external_targets": [],
            },
        }
        self.config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

    def write_cmake(self, data_dependency="core", add_cycle=False):
        text = '''
add_library(core STATIC)
add_library(MatrixHydro::Core ALIAS core)
add_library(model INTERFACE)
add_library(data INTERFACE)
add_library(physics INTERFACE)
add_library(runtime INTERFACE)
add_library(hydro INTERFACE)
add_executable(test_probe test_probe.f90)
target_link_libraries(model INTERFACE MatrixHydro::Core)
target_link_libraries(data INTERFACE {data_dependency})
target_link_libraries(physics INTERFACE MatrixHydro::Core)
target_link_libraries(runtime INTERFACE data physics model)
target_link_libraries(hydro INTERFACE runtime)
'''.format(data_dependency=data_dependency)
        if add_cycle:
            text += "\ntarget_link_libraries(core PRIVATE data)\n"
        (self.root / "CMakeLists.txt").write_text(text, encoding="utf-8")

    def write_fortran_baseline(self):
        (self.root / "src/fortran/core/core.f90").write_text(
            "module core_mod\n implicit none\nend module core_mod\n", encoding="utf-8"
        )
        (self.root / "src/fortran/model/model.f90").write_text(
            "module model_mod\n use core_mod, only: x\n implicit none\nend module model_mod\n", encoding="utf-8"
        )
        (self.root / "src/fortran/data/data.f90").write_text(
            "module data_mod\n use, intrinsic :: iso_fortran_env, only: real64\n use core_mod\n implicit none\nend module data_mod\n", encoding="utf-8"
        )
        (self.root / "src/fortran/physics/physics.f90").write_text(
            "module physics_mod\n use core_mod\n implicit none\nend module physics_mod\n", encoding="utf-8"
        )
        (self.root / "src/fortran/runtime/runtime.f90").write_text(
            "module runtime_mod\n use data_mod\n use physics_mod\n implicit none\nend module runtime_mod\n", encoding="utf-8"
        )

    def codes(self):
        return [finding.code for finding in check_architecture.run_checks(self.root, self.config_path)
                if finding.severity == "ERROR"]

    def test_valid_project_passes(self):
        self.assertEqual(self.codes(), [])

    def test_fortran_cross_partition_violation_is_detected(self):
        path = self.root / "src/fortran/data/data.f90"
        path.write_text("module data_mod\n use physics_mod\nend module data_mod\n", encoding="utf-8")
        self.assertIn("ARCH-002", self.codes())

    def test_duplicate_fortran_module_is_detected(self):
        duplicate = self.root / "src/fortran/core/duplicate.f90"
        duplicate.write_text("module core_mod\nend module core_mod\n", encoding="utf-8")
        self.assertIn("ARCH-001", self.codes())

    def test_fortran_module_cycle_is_detected(self):
        (self.root / "src/fortran/physics/a.f90").write_text(
            "module a_mod\n use b_mod\nend module a_mod\n", encoding="utf-8"
        )
        (self.root / "src/fortran/physics/b.f90").write_text(
            "module b_mod\n use a_mod\nend module b_mod\n", encoding="utf-8"
        )
        self.assertIn("ARCH-003", self.codes())

    def test_unknown_fortran_module_is_detected(self):
        path = self.root / "src/fortran/data/data.f90"
        path.write_text("module data_mod\n use mystery_module\nend module data_mod\n", encoding="utf-8")
        self.assertIn("ARCH-008", self.codes())

    def test_cmake_partition_violation_is_detected(self):
        self.write_cmake(data_dependency="physics")
        self.assertIn("ARCH-005", self.codes())

    def test_cmake_generator_expression_dependency_is_detected(self):
        self.write_cmake()
        with (self.root / "CMakeLists.txt").open("a", encoding="utf-8") as stream:
            stream.write('\ntarget_link_libraries(data INTERFACE "$<LINK_ONLY:physics>")\n')
        self.assertIn("ARCH-005", self.codes())

    def test_cmake_target_cycle_is_detected(self):
        self.write_cmake(add_cycle=True)
        self.assertIn("ARCH-006", self.codes())

    def test_production_target_cannot_depend_on_test_target(self):
        with (self.root / "CMakeLists.txt").open("a", encoding="utf-8") as stream:
            stream.write("\ntarget_link_libraries(core PRIVATE test_probe)\n")
        self.assertIn("ARCH-005", self.codes())

    def test_unmapped_fortran_directory_is_detected(self):
        extra = self.root / "src/fortran/unclassified/new_module.f90"
        extra.parent.mkdir(parents=True)
        extra.write_text("module new_module\nend module new_module\n", encoding="utf-8")
        with self.assertRaises(check_architecture.CheckError):
            check_architecture.run_checks(self.root, self.config_path)

    def test_unmapped_cmake_target_is_detected(self):
        with (self.root / "CMakeLists.txt").open("a", encoding="utf-8") as stream:
            stream.write("\nadd_library(unregistered_target INTERFACE)\n")
        self.assertIn("ARCH-004", self.codes())

    def test_fortran_continuation_and_comment_are_parsed(self):
        path = self.root / "src/fortran/data/data.f90"
        path.write_text(
            "module data_mod\n use & ! continuation comment\n   & core_mod, only: symbol\nend module data_mod\n",
            encoding="utf-8",
        )
        self.assertNotIn("ARCH-008", self.codes())
        self.assertNotIn("ARCH-002", self.codes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
