#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Matrix Hydro 静态架构依赖检查工具。

仅使用 Python 标准库，可在 Windows、Linux 和 macOS 上运行。
检查 Fortran Module 归属与 USE 依赖，以及 CMake Target 归属与依赖。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


@dataclass
class Finding:
    severity: str
    code: str
    message: str
    location: str = ""
    suggestion: str = ""


class CheckError(Exception):
    """检查配置或输入无法继续处理时抛出。"""


FORTRAN_SUFFIXES = {".f90", ".f95", ".f03", ".f08", ".f18"}
CMAKE_TARGET_KEYWORDS = {"PRIVATE", "PUBLIC", "INTERFACE", "DEBUG", "OPTIMIZED", "GENERAL"}


def _normal_path(path: str) -> str:
    return path.replace("\\", "/").strip("/")


def _strip_fortran_comment(line: str) -> str:
    """移除 Fortran 行注释，保留字符串中的感叹号。"""
    quote = None
    i = 0
    result = []
    while i < len(line):
        ch = line[i]
        if quote:
            result.append(ch)
            if ch == quote:
                if i + 1 < len(line) and line[i + 1] == quote:
                    result.append(line[i + 1])
                    i += 1
                else:
                    quote = None
        else:
            if ch in ("'", '"'):
                quote = ch
                result.append(ch)
            elif ch == "!":
                break
            else:
                result.append(ch)
        i += 1
    return "".join(result)


def _fortran_statements(path: Path) -> Iterable[Tuple[int, str]]:
    """将 Fortran 自由格式续行合并为语句，返回起始行号和语句。"""
    pending = ""
    start_line = 0
    for line_number, raw in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
        line = _strip_fortran_comment(raw).strip()
        if not line or line.startswith("#"):
            continue
        if not pending:
            start_line = line_number
        # 自由格式续行：行尾 &，下一行可选以 & 开始。
        if pending:
            line = line.lstrip()
            if line.startswith("&"):
                line = line[1:].lstrip()
        continued = line.endswith("&")
        if continued:
            line = line[:-1].rstrip()
        pending = (pending + " " + line).strip() if pending else line
        if not continued:
            yield start_line, pending
            pending = ""
    if pending:
        yield start_line, pending


def _parse_fortran_file(path: Path) -> Tuple[List[Tuple[str, int]], List[Tuple[str, str, int, str]]]:
    """解析 Module 定义及其作用域内的 USE 依赖。"""
    modules: List[Tuple[str, int]] = []
    uses: List[Tuple[str, str, int]] = []
    module_re = re.compile(r"^\s*module\s+(?!procedure\b|subroutine\b|function\b)([a-z][a-z0-9_]*)\b", re.I)
    end_module_re = re.compile(r"^\s*end\s*module\b", re.I)
    use_re = re.compile(
        r"^\s*use\s*(?:,\s*(intrinsic|non_intrinsic)\s*)?(?:::)?\s*([a-z][a-z0-9_]*)\b",
        re.I,
    )
    current_module: Optional[str] = None
    for line_number, statement in _fortran_statements(path):
        if end_module_re.match(statement):
            current_module = None
            continue
        match = module_re.match(statement)
        if match:
            current_module = match.group(1).lower()
            modules.append((current_module, line_number))
            continue
        match = use_re.match(statement)
        if match and current_module:
            nature = (match.group(1) or "").lower()
            uses.append((current_module, match.group(2).lower(), line_number, nature))
    return modules, uses


def _find_fortran_files(root: Path, config: dict) -> List[Tuple[Path, str]]:
    scan_root = root / config["fortran"].get("scan_root", "src/fortran")
    if not scan_root.exists():
        raise CheckError("Fortran 扫描目录不存在：{}".format(scan_root))

    partition_dirs = config["fortran"].get("partition_dirs", {})
    normalized = [(_normal_path(k), v) for k, v in partition_dirs.items()]
    found: List[Tuple[Path, str]] = []
    ignored = {x.lower() for x in config["fortran"].get("excluded_dirs", ["build", ".git"])}
    suffixes = {x.lower() for x in config["fortran"].get("source_suffixes", sorted(FORTRAN_SUFFIXES))}

    for path in sorted(scan_root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        relative = _normal_path(path.relative_to(root).as_posix())
        parts = {part.lower() for part in path.relative_to(root).parts}
        if parts.intersection(ignored):
            continue
        matches = [(prefix, partition) for prefix, partition in normalized
                   if relative == prefix or relative.startswith(prefix + "/")]
        if not matches:
            raise CheckError(
                "发现未登记架构分区的 Fortran 源文件：{}。请在架构检查配置中登记目录归属。".format(relative)
            )
        # 最长路径优先，允许未来存在更细粒度的子目录映射。
        prefix, partition = max(matches, key=lambda item: len(item[0]))
        found.append((path, partition))
    return found


def _cycle_paths(graph: Dict[str, Set[str]]) -> List[List[str]]:
    """使用 DFS 查找有向图中的环，返回可读环路。"""
    state: Dict[str, int] = {}
    stack: List[str] = []
    cycles: List[List[str]] = []
    seen_cycles: Set[Tuple[str, ...]] = set()

    def visit(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for nxt in sorted(graph.get(node, set())):
            if nxt not in graph:
                continue
            if state.get(nxt, 0) == 0:
                visit(nxt)
            elif state.get(nxt) == 1:
                index = stack.index(nxt)
                cycle = stack[index:] + [nxt]
                # 规范化环路，避免不同入口重复报告。
                body = cycle[:-1]
                rotations = [tuple(body[i:] + body[:i]) for i in range(len(body))]
                canonical = min(rotations) if rotations else tuple(cycle)
                if canonical not in seen_cycles:
                    seen_cycles.add(canonical)
                    cycles.append(cycle)
        stack.pop()
        state[node] = 2

    for node in sorted(graph):
        if state.get(node, 0) == 0:
            visit(node)
    return cycles


def check_fortran(root: Path, config: dict, findings: List[Finding]) -> None:
    files = _find_fortran_files(root, config)
    module_definitions: Dict[str, Tuple[str, str]] = {}
    module_partition: Dict[str, str] = {}
    module_graph: Dict[str, Set[str]] = defaultdict(set)
    module_uses: List[Tuple[str, str, int, str, str, str]] = []
    intrinsic = {x.lower() for x in config["fortran"].get("intrinsic_modules", [])}
    external = {x.lower() for x in config["fortran"].get("external_modules", [])}

    for path, partition in files:
        relative = _normal_path(path.relative_to(root).as_posix())
        modules, uses = _parse_fortran_file(path)
        for module, line in modules:
            if module in module_definitions:
                old_path, _ = module_definitions[module]
                findings.append(Finding(
                    "ERROR", "ARCH-001", "Fortran Module 重复定义：{}（另见 {}）".format(module, old_path),
                    "{}:{}".format(relative, line), "确保每个项目 Module 只有一个定义。"
                ))
            else:
                module_definitions[module] = (relative, partition)
                module_partition[module] = partition
                module_graph.setdefault(module, set())
        for source_module, used_module, line, nature in uses:
            module_uses.append((relative, partition, line, source_module, used_module, nature))

    for relative, source_partition, line, source_module, used_module, nature in module_uses:
        if nature == "intrinsic" or (nature != "non_intrinsic" and used_module in intrinsic) or used_module in external:
            continue
        if used_module not in module_partition:
            findings.append(Finding(
                "ERROR", "ARCH-008",
                "引用了未登记的 Fortran Module：{}".format(used_module),
                "{}:{}".format(relative, line),
                "若属于项目 Module，请检查源码扫描目录；若属于外部依赖，请登记到 external_modules。"
            ))
            continue
        target_partition = module_partition[used_module]
        module_graph.setdefault(source_module, set()).add(used_module)
        if source_partition != target_partition:
            allowed = set(config["partitions"].get(source_partition, {}).get("depends_on", []))
            if target_partition not in allowed:
                findings.append(Finding(
                    "ERROR", "ARCH-002",
                    "Fortran USE 依赖违反架构规则：{} 分区的 Module {} 引用 {} 分区的 Module {}".format(
                        config["partitions"].get(source_partition, {}).get("label", source_partition),
                        source_module,
                        config["partitions"].get(target_partition, {}).get("label", target_partition),
                        used_module,
                    ),
                    "{}:{}".format(relative, line),
                    "请通过 Domain Model 契约交换数据，或先评审并更新架构决策。"
                ))

    for cycle in _cycle_paths(module_graph):
        findings.append(Finding(
            "ERROR", "ARCH-003", "发现 Fortran Module 循环依赖：{}".format(" -> ".join(cycle)),
            "Fortran Module 依赖图", "拆分职责或下沉共享契约，消除循环依赖。"
        ))

    findings.append(Finding(
        "INFO", "ARCH-000", "Fortran 扫描完成：{} 个源文件，{} 个 Module。".format(
            len(files), len(module_definitions)
        ), "Fortran 静态检查"
    ))


def _strip_cmake_comments(text: str) -> str:
    """移除 CMake 注释，保留引号内的井号。"""
    out = []
    i = 0
    quote = False
    while i < len(text):
        ch = text[i]
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            quote = not quote
            out.append(ch)
            i += 1
            continue
        if ch == "#" and not quote:
            while i < len(text) and text[i] != "\n":
                i += 1
            if i < len(text):
                out.append("\n")
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _cmake_commands(path: Path) -> Iterable[Tuple[str, str, int]]:
    text = _strip_cmake_comments(path.read_text(encoding="utf-8-sig", errors="replace"))
    start_re = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(")
    pos = 0
    while True:
        match = start_re.search(text, pos)
        if not match:
            break
        command = match.group(1).lower()
        open_paren = text.find("(", match.start())
        depth = 1
        i = open_paren + 1
        quote = False
        escaped = False
        while i < len(text) and depth:
            ch = text[i]
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quote = not quote
            elif not quote and ch == "(":
                depth += 1
            elif not quote and ch == ")":
                depth -= 1
            i += 1
        if depth != 0:
            raise CheckError("CMake 命令括号不匹配：{}".format(path))
        body = text[open_paren + 1:i - 1]
        line = text.count("\n", 0, match.start()) + 1
        yield command, body, line
        pos = i


def _cmake_tokens(body: str) -> List[str]:
    # CMake 参数以空白分隔；引号中的空白作为参数内容保留。
    token_re = re.compile(r'"(?:\\.|[^"\\])*"|\S+')
    tokens = []
    for token in token_re.findall(body):
        token = token.strip()
        if len(token) >= 2 and token[0] == '"' and token[-1] == '"':
            token = token[1:-1]
        tokens.append(token)
    return tokens


def _collect_cmake(root: Path, config: dict, findings: List[Finding]):
    cmake_cfg = config["cmake"]
    scan_paths = cmake_cfg.get("scan_files", ["CMakeLists.txt"])
    cmake_files: Set[Path] = set()
    for entry in scan_paths:
        candidate = root / entry
        if candidate.is_file():
            cmake_files.add(candidate)
        elif candidate.is_dir():
            cmake_files.update(candidate.rglob("CMakeLists.txt"))
        else:
            findings.append(Finding("ERROR", "ARCH-004", "CMake 扫描路径不存在：{}".format(entry), entry))

    targets: Dict[str, Tuple[str, int, str]] = {}
    aliases: Dict[str, str] = {}
    link_calls: List[Tuple[str, List[str], str, int, str]] = []
    dependency_calls: List[Tuple[str, List[str], str, int, str]] = []

    for path in sorted(cmake_files):
        relative = _normal_path(path.relative_to(root).as_posix())
        for command, body, line in _cmake_commands(path):
            tokens = _cmake_tokens(body)
            if command in ("add_library", "add_executable") and tokens:
                name = tokens[0]
                if len(tokens) >= 3 and tokens[1].upper() == "ALIAS":
                    aliases[name] = tokens[2]
                else:
                    if name in targets:
                        findings.append(Finding("ERROR", "ARCH-004", "CMake Target 重复定义：{}".format(name), "{}:{}".format(relative, line)))
                    else:
                        targets[name] = (command, line, relative)
            elif command == "target_link_libraries" and tokens:
                link_calls.append((tokens[0], tokens[1:], relative, line, command))
            elif command == "add_dependencies" and len(tokens) >= 2:
                dependency_calls.append((tokens[0], tokens[1:], relative, line, command))

    # 解析别名，防止别名形成循环。
    def resolve(name: str) -> str:
        seen = set()
        current = name
        while current in aliases:
            if current in seen:
                raise CheckError("CMake ALIAS 存在循环：{}".format(name))
            seen.add(current)
            current = aliases[current]
        return current

    for alias, actual in aliases.items():
        if actual not in targets and actual not in aliases:
            findings.append(Finding("ERROR", "ARCH-004", "CMake ALIAS 指向不存在的 Target：{} -> {}".format(alias, actual)))

    target_partitions = cmake_cfg.get("target_partitions", {})
    external_targets = set(cmake_cfg.get("external_targets", []))
    required_targets = set(cmake_cfg.get("required_targets", []))

    for required in sorted(required_targets):
        actual = resolve(required)
        if actual not in targets:
            findings.append(Finding("ERROR", "ARCH-004", "配置要求的 CMake Target 未定义：{}".format(required)))

    # 未登记 Target 必须显式处理，避免新增生产库逃过架构检查。
    for target, (_, line, relative) in sorted(targets.items()):
        if target not in target_partitions and target not in external_targets:
            findings.append(Finding(
                "ERROR", "ARCH-004", "CMake Target 未登记架构归属：{}".format(target),
                "{}:{}".format(relative, line), "在架构检查配置 target_partitions 中登记其分区。"
            ))

    target_graph: Dict[str, Set[str]] = defaultdict(set)
    all_calls = link_calls + dependency_calls
    for source_name, raw_dependencies, relative, line, command in all_calls:
        source = resolve(source_name)
        if source not in targets:
            # 项目提供的 matrix_hydro_configure_fortran_target() 函数会通过
            # ${target_name} 接收真实 Target。仅当它链接构建基础设施目标时，
            # 该动态源 Target 才不会影响生产分区依赖判断。
            if source_name.startswith("${"):
                dynamic_architecture_dependencies = []
                for dynamic_token in raw_dependencies:
                    if dynamic_token.upper() in CMAKE_TARGET_KEYWORDS:
                        continue
                    for candidate in re.findall(r"[A-Za-z_][A-Za-z0-9_:.+-]*", dynamic_token):
                        candidate_actual = resolve(candidate)
                        if candidate_actual in targets:
                            candidate_partition = target_partitions.get(candidate_actual)
                            if candidate_partition and config["partitions"].get(candidate_partition, {}).get("check", True):
                                dynamic_architecture_dependencies.append(candidate_actual)
                if dynamic_architecture_dependencies:
                    findings.append(Finding(
                        "ERROR", "ARCH-007",
                        "动态源 Target {} 链接了生产架构 Target：{}".format(source_name, ", ".join(dynamic_architecture_dependencies)),
                        "{}:{}".format(relative, line),
                        "请将生产 Target 依赖写成可静态识别的明确声明。"
                    ))
                continue
            findings.append(Finding("ERROR", "ARCH-004", "依赖命令的源 Target 未定义：{}".format(source_name), "{}:{}".format(relative, line)))
            continue
        source_partition = target_partitions.get(source)
        if not source_partition:
            continue
        for token in raw_dependencies:
            upper = token.upper()
            if upper in CMAKE_TARGET_KEYWORDS:
                continue
            if token.startswith("${"):
                findings.append(Finding(
                    "ERROR", "ARCH-007", "CMake 依赖使用变量表达，静态检查无法确认真实 Target：{}".format(token),
                    "{}:{}".format(relative, line), "请将架构 Target 依赖显式写出，避免动态变量隐藏依赖。"
                ))
                continue
            # 生成器表达式中的显式目标名仍然可以识别；无法解析的动态表达式则报错。
            candidates = re.findall(r"[A-Za-z_][A-Za-z0-9_.+-]*(?:::[A-Za-z_][A-Za-z0-9_.+-]*)*", token)
            resolved_candidates = []
            for candidate in candidates:
                candidate_actual = resolve(candidate)
                if candidate_actual in targets:
                    resolved_candidates.append(candidate_actual)
                elif "::" in candidate and candidate not in external_targets:
                    findings.append(Finding(
                        "ERROR", "ARCH-007", "引用了未登记的命名空间 CMake Target：{}".format(candidate),
                        "{}:{}".format(relative, line), "若为第三方 Target，请登记到 external_targets。"
                    ))
            if not resolved_candidates and ("$<" in token or "${" in token):
                findings.append(Finding(
                    "ERROR", "ARCH-007", "无法静态解析 CMake 生成器表达式中的依赖：{}".format(token),
                    "{}:{}".format(relative, line), "将依赖关系改为显式 Target 引用，或扩展检查器解析规则。"
                ))
            for dependency in set(resolved_candidates):
                if dependency == source:
                    findings.append(Finding("ERROR", "ARCH-006", "CMake Target 依赖自身：{}".format(source), "{}:{}".format(relative, line)))
                    continue
                target_graph[source].add(dependency)
                dependency_partition = target_partitions.get(dependency)
                if not dependency_partition:
                    continue
                source_meta = config["partitions"].get(source_partition, {})
                dependency_meta = config["partitions"].get(dependency_partition, {})
                if not source_meta.get("check", True) or not dependency_meta.get("check", True):
                    continue
                if source_partition == dependency_partition:
                    continue
                allowed = set(source_meta.get("depends_on", []))
                if dependency_partition not in allowed:
                    findings.append(Finding(
                        "ERROR", "ARCH-005",
                        "CMake Target 依赖违反架构规则：{}（{}）依赖 {}（{}）".format(
                            source, source_meta.get("label", source_partition), dependency,
                            dependency_meta.get("label", dependency_partition)
                        ),
                        "{}:{}".format(relative, line), "调整 Target 依赖，或先完成架构评审并更新规则配置。"
                    ))

    for cycle in _cycle_paths(target_graph):
        findings.append(Finding(
            "ERROR", "ARCH-006", "发现 CMake Target 循环依赖：{}".format(" -> ".join(cycle)),
            "CMake Target 依赖图", "拆分 Target 职责或调整依赖方向，消除循环。"
        ))

    findings.append(Finding(
        "INFO", "ARCH-000", "CMake 扫描完成：{} 个 Target，{} 个 ALIAS。".format(len(targets), len(aliases)),
        "CMake 静态检查"
    ))


def run_checks(root: Path, config_path: Path) -> List[Finding]:
    if not root.exists() or not root.is_dir():
        raise CheckError("项目根目录不存在：{}".format(root))
    if not config_path.is_file():
        raise CheckError("架构检查配置文件不存在：{}".format(config_path))
    try:
        config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CheckError("无法读取架构检查配置：{}".format(exc))
    if config.get("schema_version") != 1:
        raise CheckError("不支持的架构检查配置版本：{}".format(config.get("schema_version")))
    for required in ("partitions", "fortran", "cmake"):
        if required not in config:
            raise CheckError("架构检查配置缺少字段：{}".format(required))

    findings: List[Finding] = []
    check_fortran(root, config, findings)
    _collect_cmake(root, config, findings)
    return findings


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Matrix Hydro 静态架构依赖检查工具")
    parser.add_argument("--root", default=".", help="Matrix Hydro 项目根目录，默认为当前目录")
    parser.add_argument("--config", default="docs/architecture/architecture-check-config.json", help="架构检查配置文件路径（相对于项目根目录或绝对路径）")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出检查结果")
    parser.add_argument("--json-report", help="将 JSON 检查结果另存到指定文件")
    parser.add_argument("--quiet", action="store_true", help="仅输出错误和最终状态")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = (root / config_path).resolve()

    try:
        findings = run_checks(root, config_path)
    except CheckError as exc:
        error = {"status": "CONFIG_ERROR", "error": str(exc), "findings": []}
        if args.json:
            print(json.dumps(error, ensure_ascii=False, indent=2))
        else:
            print("[配置错误] {}".format(exc), file=sys.stderr)
        if args.json_report:
            report_path = Path(args.json_report)
            if not report_path.is_absolute():
                report_path = root / report_path
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(json.dumps(error, ensure_ascii=False, indent=2), encoding="utf-8")
        return 2

    errors = [item for item in findings if item.severity == "ERROR"]
    warnings = [item for item in findings if item.severity == "WARNING"]
    status = "FAILED" if errors else "PASSED"
    result = {
        "status": status,
        "summary": {"errors": len(errors), "warnings": len(warnings), "findings": len(findings)},
        "findings": [asdict(item) for item in findings],
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if not args.quiet:
            print("=" * 68)
            print("Matrix Hydro 架构依赖检查")
            print("项目目录：{}".format(root))
            print("检查配置：{}".format(config_path))
            print("-" * 68)
        for item in findings:
            if args.quiet and item.severity == "INFO":
                continue
            prefix = {"ERROR": "错误", "WARNING": "警告", "INFO": "信息"}.get(item.severity, item.severity)
            location = " [{}]".format(item.location) if item.location else ""
            print("[{}][{}] {}{}".format(prefix, item.code, item.message, location))
            if item.suggestion and item.severity != "INFO":
                print("  建议：{}".format(item.suggestion))
        print("-" * 68)
        print("检查结果：{} | 错误：{} | 警告：{}".format("通过" if not errors else "未通过", len(errors), len(warnings)))

    if args.json_report:
        report_path = Path(args.json_report)
        if not report_path.is_absolute():
            report_path = root / report_path
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
