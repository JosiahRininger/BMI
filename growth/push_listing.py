"""Enter the A2 listing for 2.1.2 in App Store Connect, from growth/drafts/A2-metadata-2.1.2.json.

Dry run by default: it checks the JSON (growth/check_listing.py), reads App Store Connect and prints what it would
add or change. `--apply` makes those changes and appends each write to growth/audit.log. Run it only once Josiah has
OKed the A2 draft, and once version 2.1.2 exists in App Store Connect as Prepare for Submission with build 8.

Listing (always):
- A locale that isn't there yet is added: the app info's name and subtitle (privacy policy link copied from en-US)
  and the version's description, keywords, promotional text and What's New (support and marketing links copied
  from en-US). A missing en-GB, en-AU or en-CA takes the en-US name, subtitle, description and promotional text,
  with its own keywords.
- A locale that is there gets only the JSON fields whose text differs, each printed before it is changed.

Screenshots (`--screenshots`): fills the 6.9-inch iPhone and 13-inch iPad slots of es-MX, es-ES, pt-BR and fr-FR
with frames 1 to 5 from BMICalculator/Screenshots/appstore/localized/<locale>/{6.9,ipad-13}/, only where that slot
is empty, so it never replaces anything. English keeps its uploaded set.

It never deletes anything, and never touches prices, in-app purchases, review submission or release.

    ~/.appstoreconnect/venv/bin/python growth/push_listing.py [--screenshots] [--apply]
"""
import datetime
import hashlib
import json
import os
import struct
import subprocess
import sys

sys.path.insert(0, os.path.expanduser("~/.appstoreconnect"))
import asc  # noqa: E402

APP_ID = "1467544257"  # BMI Calculator; asc.APP_ID may be another app, never used here.
VERSION, BUILD = "2.1.2", "8"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METADATA = os.path.join(REPO, "growth", "drafts", "A2-metadata-2.1.2.json")
CHECKER = os.path.join(REPO, "growth", "check_listing.py")
AUDIT = os.path.join(REPO, "growth", "audit.log")
SHOTS = os.path.join(REPO, "BMICalculator", "Screenshots", "appstore", "localized")
SHOT_LOCALES = ["es-MX", "es-ES", "pt-BR", "fr-FR"]
FRAMES = ["1-calc", "2-muscle", "3-history", "4-settings", "5-dark"]
# Slot, folder and the size every frame in it must be (the same slots the English page uses).
SLOTS = {"APP_IPHONE_67": ("6.9", (1290, 2796)), "APP_IPAD_PRO_3GEN_129": ("ipad-13", (2064, 2752))}
EDITABLE = {"PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED"}
INFO_FIELDS = ("name", "subtitle")
VERSION_FIELDS = ("description", "keywords", "promotionalText", "whatsNew")


def state(resource):
    a = resource["attributes"]
    return a.get("appVersionState") or a.get("appStoreState") or a.get("state")


def audit(line):
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(AUDIT, "a", encoding="utf-8") as f:
        f.write(f"{stamp} {line} (A2, push_listing.py --apply)\n")


def short(text):
    text = (text or "").replace("\n", " ")
    return text if len(text) <= 70 else text[:67] + "..."


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(26)
    width, height = struct.unpack(">II", head[16:24])
    return (width, height), head[25]  # color type 6 = RGBA, which App Store Connect refuses


def push_listing(apply, data, version, info):
    version_locs = {l["attributes"]["locale"]: l for l in asc.get(
        f"/v1/appStoreVersions/{version['id']}/appStoreVersionLocalizations", limit=50)["data"]}
    info_locs = {l["attributes"]["locale"]: l for l in asc.get(
        f"/v1/appInfos/{info['id']}/appInfoLocalizations", limit=50)["data"]}
    if "en-US" not in version_locs or "en-US" not in info_locs:
        sys.exit("No en-US localization on 2.1.2: check the version page before entering anything.")
    english_version = version_locs["en-US"]["attributes"]
    english_info = info_locs["en-US"]["attributes"]
    print("In App Store Connect now: " + ", ".join(sorted(set(version_locs) | set(info_locs))))

    for locale, fields in data["localizations"].items():
        info_fields = {k: fields[k] for k in INFO_FIELDS if k in fields}
        version_fields = {k: fields[k] for k in VERSION_FIELDS if k in fields}

        # App information page: name and subtitle.
        if locale in info_locs:
            current = info_locs[locale]["attributes"]
            changes = {k: v for k, v in info_fields.items() if current.get(k) != v}
            for k, v in changes.items():
                print(f"{'change' if apply else 'would change'}  {locale} {k}: {short(current.get(k))!r} -> {short(v)!r}")
            if apply and changes:
                loc_id = info_locs[locale]["id"]
                asc.patch(f"/v1/appInfoLocalizations/{loc_id}", {"data": {
                    "type": "appInfoLocalizations", "id": loc_id, "attributes": changes}})
                audit(f"PATCH /v1/appInfoLocalizations/{loc_id} locale={locale} {','.join(changes)}")
        else:
            attrs = {"locale": locale,
                     "name": info_fields.get("name", english_info.get("name")),
                     "subtitle": info_fields.get("subtitle", english_info.get("subtitle")),
                     "privacyPolicyUrl": english_info.get("privacyPolicyUrl")}
            print(f"{'add' if apply else 'would add'}  {locale} app info: {attrs['name']} | {attrs['subtitle']}")
            if apply:
                made = asc.post("/v1/appInfoLocalizations", {"data": {
                    "type": "appInfoLocalizations", "attributes": attrs,
                    "relationships": {"appInfo": {"data": {"type": "appInfos", "id": info["id"]}}}}})["data"]
                audit(f"POST /v1/appInfoLocalizations locale={locale} app={APP_ID} -> {made['id']}")

        # Version page: description, keywords, promotional text, What's New.
        if locale in version_locs:
            current = version_locs[locale]["attributes"]
            changes = {k: v for k, v in version_fields.items() if current.get(k) != v}
            for k, v in changes.items():
                print(f"{'change' if apply else 'would change'}  {locale} {k}: {short(current.get(k))!r} -> {short(v)!r}")
            if not changes:
                print(f"have  {locale} version text")
            if apply and changes:
                loc_id = version_locs[locale]["id"]
                asc.patch(f"/v1/appStoreVersionLocalizations/{loc_id}", {"data": {
                    "type": "appStoreVersionLocalizations", "id": loc_id, "attributes": changes}})
                audit(f"PATCH /v1/appStoreVersionLocalizations/{loc_id} locale={locale} {','.join(changes)}")
        else:
            attrs = {"locale": locale,
                     "description": version_fields.get("description", english_version.get("description")),
                     "keywords": version_fields["keywords"],
                     "promotionalText": version_fields.get("promotionalText", english_version.get("promotionalText")),
                     "whatsNew": version_fields["whatsNew"],
                     "supportUrl": english_version.get("supportUrl"),
                     "marketingUrl": english_version.get("marketingUrl")}
            print(f"{'add' if apply else 'would add'}  {locale} version text: keywords {short(attrs['keywords'])}")
            if apply:
                made = asc.post("/v1/appStoreVersionLocalizations", {"data": {
                    "type": "appStoreVersionLocalizations", "attributes": attrs,
                    "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}})["data"]
                audit(f"POST /v1/appStoreVersionLocalizations locale={locale} app={APP_ID} -> {made['id']}")


def upload(set_id, path):
    import requests  # only needed here, and installed in ~/.appstoreconnect/venv
    with open(path, "rb") as f:
        data = f.read()
    reserved = asc.post("/v1/appScreenshots", {"data": {
        "type": "appScreenshots",
        "attributes": {"fileName": os.path.basename(path), "fileSize": len(data)},
        "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": set_id}}},
    }})["data"]
    for operation in reserved["attributes"]["uploadOperations"]:
        chunk = data[operation["offset"]:operation["offset"] + operation["length"]]
        headers = {h["name"]: h["value"] for h in operation["requestHeaders"]}
        requests.request(operation["method"], operation["url"], headers=headers, data=chunk, timeout=120).raise_for_status()
    asc.patch(f"/v1/appScreenshots/{reserved['id']}", {"data": {
        "type": "appScreenshots", "id": reserved["id"],
        "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()},
    }})
    audit(f"POST /v1/appScreenshots set={set_id} {os.path.relpath(path, REPO)} -> {reserved['id']}")


def push_screenshots(apply, version):
    problems = []
    for locale in SHOT_LOCALES:
        for folder, size in SLOTS.values():
            for frame in FRAMES:
                path = os.path.join(SHOTS, locale, folder, f"{frame}.png")
                if not os.path.exists(path):
                    problems.append(f"missing {os.path.relpath(path, REPO)}")
                    continue
                got, color = png_size(path)
                if got != size:
                    problems.append(f"{os.path.relpath(path, REPO)} is {got}, not {size}")
                if color in (4, 6):
                    problems.append(f"{os.path.relpath(path, REPO)} has an alpha channel")
    if problems:
        sys.exit("Not uploading any screenshots:\n" + "\n".join(problems))
    pages = {l["attributes"]["locale"]: l["id"] for l in asc.get(
        f"/v1/appStoreVersions/{version['id']}/appStoreVersionLocalizations", limit=50)["data"]}
    for locale in SHOT_LOCALES:
        if locale not in pages:
            print(f"skip  {locale} screenshots: no page yet (run without --screenshots and --apply first)")
            continue
        sets = {s["attributes"]["screenshotDisplayType"]: s["id"] for s in asc.get(
            f"/v1/appStoreVersionLocalizations/{pages[locale]}/appScreenshotSets")["data"]}
        for slot, (folder, _) in SLOTS.items():
            if slot in sets and asc.get(f"/v1/appScreenshotSets/{sets[slot]}/appScreenshots")["data"]:
                print(f"have  {locale} {slot}")
                continue
            print(f"{'upload' if apply else 'would upload'}  {locale} {slot}: {len(FRAMES)} frames from {folder}/")
            if not apply:
                continue
            if slot not in sets:
                sets[slot] = asc.post("/v1/appScreenshotSets", {"data": {
                    "type": "appScreenshotSets", "attributes": {"screenshotDisplayType": slot},
                    "relationships": {"appStoreVersionLocalization": {
                        "data": {"type": "appStoreVersionLocalizations", "id": pages[locale]}}},
                }})["data"]["id"]
                audit(f"POST /v1/appScreenshotSets locale={locale} {slot} -> {sets[slot]}")
            for frame in FRAMES:
                upload(sets[slot], os.path.join(SHOTS, locale, folder, f"{frame}.png"))


def main():
    apply = "--apply" in sys.argv
    if subprocess.run([sys.executable, "-I", CHECKER]).returncode != 0:
        sys.exit("growth/check_listing.py failed, so nothing is sent.")
    with open(METADATA, encoding="utf-8") as f:
        data = json.load(f)
    if (data["appleId"], data["version"], data["build"]) != (APP_ID, VERSION, BUILD):
        sys.exit("The JSON is for another app, version or build.")

    versions = asc.get(f"/v1/apps/{APP_ID}/appStoreVersions", limit=20)["data"]
    version = next((v for v in versions if v["attributes"]["platform"] == "IOS"
                    and v["attributes"]["versionString"] == VERSION and state(v) in EDITABLE), None)
    infos = asc.get(f"/v1/apps/{APP_ID}/appInfos")["data"]
    info = next((i for i in infos if state(i) in EDITABLE), None)
    if version is None or info is None:
        print(f"No iOS {VERSION} version (and app info) open for edits yet: create {VERSION} in App Store Connect first.")
        return
    build = asc.get(f"/v1/appStoreVersions/{version['id']}/build")["data"]
    build_number = build["attributes"]["version"] if build else None
    print(f"Target: iOS {VERSION} ({state(version)}), build {build_number or 'not attached yet'}, app info {info['id']}.")
    if build_number not in (None, BUILD):
        print(f"Note: the attached build is {build_number}, not {BUILD}.")

    push_listing(apply, data, version, info)
    if "--screenshots" in sys.argv:
        push_screenshots(apply, version)
    if not apply:
        print("Dry run: nothing was sent. Add --apply to make these changes.")


if __name__ == "__main__":
    main()
