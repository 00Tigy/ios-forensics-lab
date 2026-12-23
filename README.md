# iOS Forensics Lab

A digital forensics project on the iPhone 12 Pro Max. The Python scanner records which device information and iOS services are accessible over USB as host trust and the device lock state change. The scanner was developed alongside a separate literature and vendor review of hardware acquisition options for the iPhone 12 generation.

The scanner can also be used to probe USB access on other iPhone models. Available services depend on the iOS version, lock state, and host pairing status. The results below were measured on an iPhone 12 Pro Max.

## What the scanner checks

- USB detection by the host and device discovery through USBMUX.
- Lockdown communication, available device properties, and the pairing status reported by `pymobiledevice3`.
- Directory listings through Apple File Conduit (AFC), application metadata through Installation Proxy, and diagnostic information through Diagnostics Relay.

The scanner records detection, service startup, and information retrieval as separate outcomes. It uses `autopair=False` and can use an existing pairing record. The operator enters the host trust status and device state for each run.

## Setup

Connect an iPhone that you are authorized to examine via a USB data cable. Install the pinned `pymobiledevice3` version from `requirements.txt`.

### Windows

Use Python 3.12 and install iTunes for Apple Mobile Device Service. The Windows scanner uses PowerShell's `Get-PnpDevice` for host-side USB detection.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe evaluation.py
```

### Linux

Use the scanner revision with the `lsusb` backend. On Kali or Debian, install `usbutils` for `lsusb` and `usbmuxd` for iOS device communication.

```bash
sudo apt install usbutils usbmuxd python3-venv
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
.venv/bin/python evaluation.py
```

## Running a scan

Enter `trusted` for a previously paired host or `unknown` for a host without an established trust relationship. Select the device state as observed before the scan.

| Input | Device state |
| --- | --- |
| `unlocked` | Currently unlocked after boot. |
| `AFU` | Locked again after the first unlock since boot. |
| `BFU` | Locked before the first unlock since boot. |

`main.py` writes one timestamped JSON file per scan to `results/`. Run `evaluation.py` after collecting the scans to generate `results/evaluation.csv`, which compares capabilities across runs. Raw scan files can contain device identifiers, application metadata, and diagnostic data. Redact those fields before publishing example results.

## Test results

The experiment used an iPhone 12 Pro Max (`iPhone13,4`) running iOS 27.0.1 (build `24A446`). It ran on Kali Linux with Python 3.14.7, `usbmuxd` 1.1.1, and `pymobiledevice3` 11.71.0. Each configuration was run once.

| Host | Unlocked | AFU, locked | BFU |
| --- | --- | --- | --- |
| Trusted | All three queries succeeded | All three queries succeeded | Lockdown responded. All three service starts returned `PasswordRequiredError`. |
| Unknown | Service startup stopped locally with `NotPairedError` | Service startup stopped locally with `NotPairedError` | USBMUX was unavailable during this run. |

On the trusted host, the unlocked and locked AFU runs returned identical service responses, covering 11 AFC directory entries, 250 application records, and four diagnostic categories. In the unknown-host BFU run, USBMUX was unavailable, so the scanner could not attempt the iOS service queries.

[Full results matrix](results/evaluation.csv)

## Project files

| File | Purpose |
| --- | --- |
| `main.py` | Runs a scan and records the operator's input. |
| `identifikation.py` | Checks USB and USBMUX detection, then queries Lockdown. |
| `access.py` | Queries AFC, Installation Proxy, and Diagnostics Relay. |
| `logger.py` | Writes the timestamped JSON scan. |
| `evaluation.py` | Builds the CSV comparison from the JSON scans. |
| `requirements.txt` | Pins the Python dependency. |

## References

- [pymobiledevice3 11.71.0](https://pypi.org/project/pymobiledevice3/11.71.0/)
- [pymobiledevice3 installation and platform requirements](https://github.com/doronz88/pymobiledevice3/blob/master/docs/installation.md)
- [Apple Platform Security - Physical pairing model security](https://support.apple.com/guide/security/physical-pairing-model-security-secadb5b6434/web)