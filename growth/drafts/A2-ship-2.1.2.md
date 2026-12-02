# A2 ship checklist: 2.1.2 (8) with Spanish, Portuguese and French listings

For Josiah, on the Mac, in order. The listing text is in `growth/drafts/A2-listing-es-pt-fr.md` (read it first, with its questions); the same text for scripts is `growth/drafts/A2-metadata-2.1.2.json`. Nothing here has been entered in App Store Connect.

Paths assume the repo is at `~/Developer/BMI`. Xcode 27.1 is the ship toolchain (CLAUDE.md). Where a command needs it, it's pinned the way the Charadinary scripts pin it, without touching `xcode-select`:

```
export DEVELOPER_DIR=/Applications/Xcode-27.1.0-Release.Candidate.app/Contents/Developer   # or the final 27.1's path
```

## 0. Before you start (5 minutes)

- [ ] Answer the six questions at the top of the A2 draft, especially **what is live**. The dry run in step 3 lists every localization App Store Connect has and shows the current text next to the new text, so it answers that question for you.
- [ ] Check the text still passes:
  ```
  cd ~/Developer/BMI && git fetch && git checkout claude/bmi-localized-listings
  python3 -I growth/check_listing.py
  ```
  It ends with `All listing fields pass.` After any edit to the draft, run it with `--build` to rebuild the JSON.

## 1. Archive and upload 2.1.2 (8) with Xcode 27.1

The binary is `master` as merged in #3 (`project.yml`: `MARKETING_VERSION` 2.1.2, `CURRENT_PROJECT_VERSION` 8). This branch only adds a comment to `ScreenshotHarness.swift` (DEBUG only), so archiving from `master` or from this branch gives the same app.

- [ ] Generate and open the project:
  ```
  cd ~/Developer/BMI && git checkout master && git pull
  cd BMICalculator && xcodegen generate
  grep -n "MARKETING_VERSION\|CURRENT_PROJECT_VERSION" project.yml   # 2.1.2 and 8, twice each
  open -a "$DEVELOPER_DIR/../.." BMICalculator.xcodeproj
  ```
- [ ] In Xcode 27.1: scheme **BMICalculator**, destination **Any iOS Device (arm64)**, **Product > Archive**, then **Distribute App > App Store Connect > Upload**.
- [ ] Wait for the build to finish processing (email from App Store Connect, usually under an hour).

## 2. Add the localizations in App Store Connect

- [ ] **Apps > BMI Calculator > iOS App > "+"**: create version **2.1.2**, and select build **8** on its page once it has processed.
- [ ] The new languages are added in step 3 by the script (it creates each missing localization). By hand instead: on the version page, open the language menu at the top right (it reads "English (U.S.)") and add **Spanish (Mexico)**, **Spanish (Spain)**, **Portuguese (Brazil)** and **French**, plus **English (U.K.)**, **English (Australia)** and **English (Canada)** if they aren't there.
- [ ] No French (Canada) for now (question 5 in the draft).

## 3. Paste or push the metadata

The script is the fast way: 8 localizations, up to 6 fields each. It follows the Charadinary `listing-localizations.py` pattern (`~/.appstoreconnect/asc.py`), is a dry run unless you add `--apply`, only adds what's missing or changes what differs, never deletes, and logs each write to `growth/audit.log`.

- [ ] Dry run, read every line it prints:
  ```
  cd ~/Developer/BMI && git checkout claude/bmi-localized-listings
  ~/.appstoreconnect/venv/bin/python growth/push_listing.py
  ```
  It prints the localizations App Store Connect has now, then `would add` or `would change` per field with the current and new text. If an English name or subtitle differs from `BMI Calculator: Weight Index` / `BMI Tracker & Trend Charts`, see question 1 before going on.
- [ ] Enter it:
  ```
  ~/.appstoreconnect/venv/bin/python growth/push_listing.py --apply
  ```
- [ ] Or by hand, per localization, from the A2 draft (open the `.md` in an editor and copy from there, so the French no-break spaces come along): **App Information** page: Name, Subtitle. **2.1.2 version** page: Promotional Text, Description, Keywords, What's New. English (U.K.), (Australia) and (Canada) only change Keywords and What's New; if one is new, give it the English (U.S.) name, subtitle, description and promotional text first. English (U.S.) only gets What's New.
- [ ] Spot-check one locale in App Store Connect (French: the space before each colon is there and the page saved without a length error).

## 4. Capture and upload the screenshots

5 frames per language, at the two sizes App Store Connect requires for this app: **6.9-inch iPhone** (1290 x 2796) and **13-inch iPad** (2064 x 2752). Smaller iPhones use the 6.9-inch set. English keeps its uploaded set; a slot left empty in a new language shows the English screenshots. The iPhone Duo slot can't be scripted (the fold is set by hand in Device Hub), so it's left to fall back to English.

Same body in every language, metric (what Mexico, Spain, Brazil and France use): 1.77 m, 72 kg (BMI 23.0) for the calculator, history, settings and dark frames, 87 kg (27.8, scrolled to the "Muscle counts as weight" note) for frame 2. Numbers come out in each region's format (23.0 in Mexico, 23,0 in Spain, Brazil and France).

- [ ] Find the iOS 27.0 simulators (the 27.1 runtime only has the iPhone Duo):
  ```
  pick() { xcrun simctl list devices available -j | python3 -c 'import json,sys; n=sys.argv[1]; d=json.load(sys.stdin)["devices"]; print(next(x["udid"] for r,v in d.items() if r.endswith("iOS-27-0") for x in v if x["name"]==n))' "$1"; }
  IPHONE=$(pick "iPhone 17 Pro Max"); IPAD=$(pick "iPad Pro 13-inch (M5)"); echo "$IPHONE $IPAD"
  ```
  If one is missing: `xcrun simctl create "iPhone 17 Pro Max" "iPhone 17 Pro Max" com.apple.CoreSimulator.SimRuntime.iOS-27-0` (and the same for the iPad).
- [ ] Build Debug (the screenshot harness is compiled out of Release) and install it on both:
  ```
  cd ~/Developer/BMI/BMICalculator && xcodegen generate
  xcodebuild -project BMICalculator.xcodeproj -scheme BMICalculator -configuration Debug \
    -destination "id=$IPHONE" -derivedDataPath build/shots CODE_SIGNING_ALLOWED=NO build
  for d in "$IPHONE" "$IPAD"; do
    xcrun simctl boot "$d" 2>/dev/null || true
    xcrun simctl install "$d" build/shots/Build/Products/Debug-iphonesimulator/BMICalculator.app
  done
  ```
- [ ] Capture (about 2 minutes per language per device; each shot waits for the app's ready signal):
  ```
  cd Screenshots/appstore
  ./capture_localized.sh "$IPHONE" iphone     # es-MX es-ES pt-BR fr-FR by default
  ./capture_localized.sh "$IPAD" ipad
  ```
  Raw files land in `localized/raw/<iphone|ipad>/<locale>/`. A locale can be redone alone: `./capture_localized.sh "$IPAD" ipad fr-FR`.
- [ ] Add the captions (needs Pillow: `python3 -m pip install --user pillow` if it's missing):
  ```
  python3 frame_shots.py --device iphone
  python3 frame_shots.py --device ipad
  open localized
  ```
  Framed files land in `localized/<locale>/6.9/` and `localized/<locale>/ipad-13/`, named `1-calc` to `5-dark`. A `note:` line means a caption was set a little smaller to fit; a `WARNING:` line means it still didn't fit, so shorten it in `CAPTIONS` in `frame_shots.py`.
- [ ] Look at all 40 before uploading: every screen in the right language, nothing cut off (Spanish and French run longer than English), 9:41 in the status bar, frame 2 shows the muscle note, frame 5 is dark.
- [ ] Upload, either with the script (fills only empty slots, dry run first):
  ```
  cd ~/Developer/BMI
  ~/.appstoreconnect/venv/bin/python growth/push_listing.py --screenshots
  ~/.appstoreconnect/venv/bin/python growth/push_listing.py --screenshots --apply
  ```
  or by dragging: each new language's version page, **iPhone 6.9" Display**, drop `1-calc` to `5-dark` in order; then **iPad 13" Display**, the same from `ipad-13/`.
- [ ] Commit the framed sets (`localized/<locale>/`) if you want them in the repo next to the English ones; the raw captures can stay local.

## 5. Approval file (repo flow)

The growth guard blocks review submission and release until `growth/approvals/<kind>.ok` names the exact change you approved. It's the record even when you click Submit yourself, and a Claude session can't submit without it. Delete each file once it's used.

- [ ] Before submitting:
  ```
  cd ~/Developer/BMI
  printf '%s\n' "Submit BMI Calculator 2.1.2 (8) to App Review with the A2 listings: es-MX, es-ES, pt-BR, fr-FR, en-GB/en-AU/en-CA keywords and What's New, as in growth/drafts/A2-metadata-2.1.2.json. Approved by Josiah, $(date +%F)." > growth/approvals/submit.ok
  ```
- [ ] If the release is manual, before releasing: the same with `release.ok` and "Release BMI Calculator 2.1.2 (8) to the App Store".

## 6. Submit

- [ ] On the 2.1.2 page: build 8 selected, What's New filled for every localization (App Store Connect blocks the submission otherwise; if the dry run listed a localization the JSON doesn't cover, give it the English (U.S.) What's New), screenshots present for each new language or knowingly left to English.
- [ ] Optional App Review note: "2.1.2 translates the app into Spanish, Brazilian Portuguese and French. No new features, purchases or data collection."
- [ ] **Add for Review**, then **Submit to App Review**. Version release: your call (manual lets you check the new pages first).
- [ ] Delete `growth/approvals/submit.ok` (and `release.ok` once released).
- [ ] Once live, check the pages: Mexico https://apps.apple.com/mx/app/id1467544257, Spain https://apps.apple.com/es/app/id1467544257, Brazil https://apps.apple.com/br/app/id1467544257, France https://apps.apple.com/fr/app/id1467544257, and the US Spanish page https://apps.apple.com/us/app/id1467544257?l=es-MX.
- [ ] Put the release date in the A2 line of `growth/changelog.md`; the check is 28 days later.
