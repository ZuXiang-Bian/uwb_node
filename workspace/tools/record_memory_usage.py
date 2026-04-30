#!/usr/bin/env python3
import argparse
import csv
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree


PROGRAM_SIZE_RE = re.compile(
    r"Program Size:\s*Code=(\d+)\s+RO-data=(\d+)\s+RW-data=(\d+)\s+ZI-data=(\d+)"
)


def parse_int(text):
    return int(text.strip(), 0)


def pct(used, total):
    return (used / total * 100.0) if total else 0.0


def parse_program_size(build_log):
    text = build_log.read_text(encoding="utf-8", errors="ignore")
    matches = PROGRAM_SIZE_RE.findall(text)
    if not matches:
        return None

    code, ro_data, rw_data, zi_data = map(int, matches[-1])
    return {
        "source": "build-log",
        "code": code,
        "ro_data": ro_data,
        "rw_data": rw_data,
        "zi_data": zi_data,
        "flash_used": code + ro_data + rw_data,
        "ram_used": rw_data + zi_data,
    }


def first_text(root, path):
    node = root.find(path)
    if node is None or node.text is None:
        raise ValueError(f"Missing XML value: {path}")
    return node.text.strip()


def read_project(project):
    root = ElementTree.parse(project).getroot()
    irom_size = parse_int(first_text(root, ".//IROM/Size"))
    iram_size = parse_int(first_text(root, ".//IRAM/Size"))

    output_dir = first_text(root, ".//OutputDirectory")
    output_name = first_text(root, ".//OutputName")
    output_dir = output_dir.replace("\\", "/")
    axf = (project.parent / output_dir / f"{output_name}.axf").resolve()

    return {
        "flash_total": irom_size,
        "ram_total": iram_size,
        "axf": axf,
    }


def parse_fromelf(fromelf, axf):
    if not fromelf.exists():
        raise FileNotFoundError(f"fromelf not found: {fromelf}")
    if not axf.exists():
        raise FileNotFoundError(f"AXF file not found: {axf}")

    result = subprocess.run(
        [str(fromelf), "--info=sizes", str(axf)],
        check=True,
        capture_output=True,
        text=True,
        errors="ignore",
    )
    output = result.stdout

    grand_total = re.search(
        r"^\s*(\d+)\s+\d+\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s+Grand Totals\s*$",
        output,
        re.MULTILINE,
    )
    total_rom = re.search(r"Total ROM Size .*?\s+(\d+)\s+\(", output)
    total_rw = re.search(r"Total RW\s+Size .*?\s+(\d+)\s+\(", output)

    if not grand_total:
        raise ValueError("Unable to parse Grand Totals from fromelf output")

    code = int(grand_total.group(1))
    ro_data = int(grand_total.group(2))
    rw_data = int(grand_total.group(3))
    zi_data = int(grand_total.group(4))

    return {
        "source": "fromelf",
        "code": code,
        "ro_data": ro_data,
        "rw_data": rw_data,
        "zi_data": zi_data,
        "flash_used": int(total_rom.group(1)) if total_rom else code + ro_data + rw_data,
        "ram_used": int(total_rw.group(1)) if total_rw else rw_data + zi_data,
    }


def unique_report_path(output_dir, timestamp):
    path = output_dir / f"memory_{timestamp}.log"
    if not path.exists():
        return path

    index = 1
    while True:
        candidate = output_dir / f"memory_{timestamp}_{index}.log"
        if not candidate.exists():
            return candidate
        index += 1


def write_report(output_dir, project, data):
    output_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")
    report_path = unique_report_path(output_dir, timestamp)

    flash_percent = pct(data["flash_used"], data["flash_total"])
    ram_percent = pct(data["ram_used"], data["ram_total"])

    lines = [
        f"Time:        {now.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Project:     {project}",
        f"Source:      {data['source']}",
        "",
        f"Code:        {data['code']} B",
        f"RO-data:     {data['ro_data']} B",
        f"RW-data:     {data['rw_data']} B",
        f"ZI-data:     {data['zi_data']} B",
        "",
        f"Flash:      {data['flash_used']} / {data['flash_total']} B ({flash_percent:.2f}%)",
        f"RAM:        {data['ram_used']} / {data['ram_total']} B ({ram_percent:.2f}%)",
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="ascii")

    history_path = output_dir / "memory_history.csv"
    write_header = not history_path.exists()
    with history_path.open("a", newline="", encoding="ascii") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                "time",
                "source",
                "code",
                "ro_data",
                "rw_data",
                "zi_data",
                "flash_used",
                "flash_total",
                "flash_percent",
                "ram_used",
                "ram_total",
                "ram_percent",
                "report_file",
            ],
        )
        if write_header:
            writer.writeheader()
        writer.writerow(
            {
                "time": now.strftime("%Y-%m-%d %H:%M:%S"),
                "source": data["source"],
                "code": data["code"],
                "ro_data": data["ro_data"],
                "rw_data": data["rw_data"],
                "zi_data": data["zi_data"],
                "flash_used": data["flash_used"],
                "flash_total": data["flash_total"],
                "flash_percent": f"{flash_percent:.2f}",
                "ram_used": data["ram_used"],
                "ram_total": data["ram_total"],
                "ram_percent": f"{ram_percent:.2f}",
                "report_file": report_path.name,
            }
        )

    return report_path


def main():
    parser = argparse.ArgumentParser(description="Record Keil memory usage.")
    parser.add_argument("--build-log", required=True, type=Path)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--fromelf", required=True, type=Path)
    args = parser.parse_args()

    if not args.build_log.exists():
        raise FileNotFoundError(f"Build log not found: {args.build_log}")
    if not args.project.exists():
        raise FileNotFoundError(f"Project file not found: {args.project}")

    project_info = read_project(args.project)
    try:
        data = parse_fromelf(args.fromelf, project_info["axf"])
    except Exception as fromelf_error:
        data = parse_program_size(args.build_log)
        if data is None:
            raise fromelf_error

    data["flash_total"] = project_info["flash_total"]
    data["ram_total"] = project_info["ram_total"]

    report_path = write_report(args.output_dir, args.project, data)
    print(f"[MEMORY] {report_path}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[MEMORY] {exc}", file=sys.stderr)
        sys.exit(1)
