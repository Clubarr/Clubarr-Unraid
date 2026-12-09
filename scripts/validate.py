#!/usr/bin/env python3
"""Validate the Clubarr Unraid template and CA profile (stdlib only).

Usage: validate.py [repo_dir]           structural checks
       validate.py [repo_dir] --self-test  also prove the checks reject bad templates
"""
import os
import sys
import xml.etree.ElementTree as ET

RAW = "https://raw.githubusercontent.com/Clubarr/Clubarr-Unraid/main/"
STABLE_IMAGE = "ghcr.io/clubarr/clubarr:latest"
REQUIRED = ["Name", "Repository", "Registry", "Network", "Privileged", "Support", "Project",
            "Overview", "Category", "WebUI", "TemplateURL", "Icon"]
HTTPS = ["Registry", "Support", "Project", "TemplateURL", "Icon"]
CONFIG_TYPES = {"Port", "Path", "Variable", "Device", "Label"}


def check_template(text):
    errors = []
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return [f"not well-formed XML: {e}"]
    if root.tag != "Container" or root.get("version") != "2":
        errors.append('root must be <Container version="2">')
    val = {t: (root.findtext(t) or "").strip() for t in REQUIRED}
    errors += [f"<{t}> is missing or empty" for t, v in val.items() if not v]
    # Only the stable production image belongs in Community Applications.
    if val["Repository"] != STABLE_IMAGE:
        errors.append(f"<Repository> must be {STABLE_IMAGE} (beta, dev and pinned tags stay out of CA)")
    if val["Privileged"] != "false":
        errors.append("<Privileged> must be false")
    errors += [f"<{t}> must be an https URL" for t in HTTPS if val[t] and not val[t].startswith("https://")]
    if val["TemplateURL"] and val["TemplateURL"] != RAW + "clubarr.xml":
        errors.append(f"<TemplateURL> must be {RAW}clubarr.xml")
    if val["Icon"] and val["Icon"] != RAW + "clubarr-icon.png":
        errors.append(f"<Icon> must be {RAW}clubarr-icon.png")
    configs = root.findall("Config")
    if not configs:
        errors.append("no <Config> entries")
    for c in configs:
        name = c.get("Name") or "?"
        if not c.get("Name") or not c.get("Target") or c.get("Type") not in CONFIG_TYPES:
            errors.append(f"<Config {name}> needs Name, Target and a Type in {sorted(CONFIG_TYPES)}")
        if c.get("Type") == "Path" and c.get("Target") == "/config" and "clubarr" not in (c.get("Default") or ""):
            errors.append("/config default must be the Clubarr appdata path")
    return errors


def check_profile(text):
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return [f"ca_profile.xml not well-formed: {e}"]
    errors = [] if root.tag == "Maintainer" else ["ca_profile.xml root must be <Maintainer>"]
    if (root.findtext("Icon") or "").strip() != RAW + "clubarr-icon.png":
        errors.append("ca_profile.xml <Icon> must be the repository icon")
    if not (root.findtext("Profile") or "").strip():
        errors.append("ca_profile.xml <Profile> is empty")
    return errors


def self_test(good):
    bad = {
        "beta image": good.replace(STABLE_IMAGE, "ghcr.io/clubarr/clubarr:beta"),
        "privileged": good.replace("<Privileged>false", "<Privileged>true"),
        "http support": good.replace("<Support>https://", "<Support>http://"),
        "broken xml": good.replace("</Container>", ""),
    }
    for label, text in bad.items():
        assert check_template(text), f"self-test: {label} was accepted"
    print(f"self-test: {len(bad)} bad templates rejected")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    repo = args[0] if args else "."
    errors = []
    templates = sorted(f for f in os.listdir(repo) if f.endswith(".xml") and f != "ca_profile.xml")
    # CA reads every XML file here, so a second template (beta, dev) would be listed too.
    if templates != ["clubarr.xml"]:
        errors.append(f"exactly one template (clubarr.xml) allowed, found {templates}")
    good = open(os.path.join(repo, "clubarr.xml"), encoding="utf-8").read()
    errors += check_template(good)
    errors += check_profile(open(os.path.join(repo, "ca_profile.xml"), encoding="utf-8").read())
    icon = os.path.join(repo, "clubarr-icon.png")
    if not os.path.isfile(icon) or open(icon, "rb").read(8) != b"\x89PNG\r\n\x1a\n":
        errors.append("clubarr-icon.png missing or not a PNG")
    if "--self-test" in sys.argv:
        self_test(good)
    for e in errors:
        print(f"::error::{e}")
    if errors:
        sys.exit(1)
    print("template and profile valid")


if __name__ == "__main__":
    main()
