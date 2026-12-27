# Microsoft Store MSIX feasibility test — PASSED

Date: 2026-12-27
Result: **the packaged app installs and runs from MSIX on this machine.**

## What was done
Built a self-contained MSIX package from the verified candidate-A bundle
(`cirrusredact-package/msix/CirrusRedactApp_v2.msix`, 1.46 GB, 30k files):
- Hand-authored AppxManifest.xml: package identity, `runFullTrust`,
  `privateNetworkClientServer`, `internetClient` capabilities; entry
  `CirrusRedactLauncher.exe` (a tiny C# bootstrap that starts bundled
  `python.exe _internal/launcher.py`).
- `makeappx.exe pack` (Windows SDK 10.0.26100).
- Signed with a self-signed code-signing cert (`signtool /fd SHA256`).
- Installed via `Add-AppxPackage` to the sandboxed read-only
  `C:\Program Files\WindowsApps\CirrusRedact.Desktop_0.1.0.0_x64\...`.
- Launched from the Start Menu (`shell:AppsFolder\...!CirrusRedact`).

## Verified from the MSIX install location
- Launcher exe + python.exe both running from the WindowsApps package tree.
- Native "Cirrus Redact" WebView2 window opened.
- Backend on 127.0.0.1:8000 served.
- `POST /redact/text` returned correct Slovenian redaction
  (`<NAME_FAMILY>`, `<SSN>`, `<PHONE_NUMBER>`, `<EMAIL_ADDRESS>`, `<IBAN_CODE>`).

So the read-only-MSIX concern did NOT block the app: the model cache and
tesseract (read inside the package) work from a sandboxed read-only location,
and loopback+WebView2 work under `runFullTrust` + the declared capabilities.

## Blockers hit and fixed
1. **signtool 0x800700C1 (BAD EXE FORMAT)** — caused by a *phantom security
   directory* in 4 bundled CPython runtime files (`vcruntime140.dll`,
   `vcruntime140_1.dll`, `tcl86t.dll`, `tk86t.dll`): IMAGE_DIRECTORY_ENTRY_SECURITY
   VA == EOF but non-zero size, no actual cert. Fix: zero the security-directory
   entry in vcruntime140* (unsigned, safe), and DELETE tcl86t/tk86t (unused —
   app doesn't use tkinter). Re-scan with pefile confirmed 0 problems.
2. **0x800B0109 cert not trusted** — App Installer checks the **Local Machine**
   store, not the current-user store. Fix: `certutil -addstore Root` and
   `-addstore TrustedPeople` into the LocalMachine store (required elevation /
   UAC), plus current-user copies.
3. The X509Store PowerShell object call hung (never returned); `certutil`
   worked where `.NET X509Store` did not.

## Prerequisites for repeatability / Store
- WebView2 runtime present on the target (built into Windows 11; Evergreen on Win10).
- For a real consumer: cert issued by a trusted CA, **or let the Microsoft Store
  sign it on submission** (recommended — Store provides code signing). The UAC +
  machine-store cert step is dev-only.
- Optional shaver: drop tcl86t/tk86t and any unused .exe from the bundle.

## Honest limits
- Tested on THIS machine (Windows 11 build 26300), not a clean VM. Still needs a
  clean-machine run and a real Store submission + review.
- MSIX size 1.46 GB; Store cap is 25 GB, so compliant, but large for download.
- Full Store certification (functional review, privacy, content) is separate and
  unverified here.
- This was a local signed install, not an App Store publish.