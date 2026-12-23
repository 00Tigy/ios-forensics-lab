import asyncio
from pymobiledevice3.usbmux import list_devices
from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.exceptions import ConnectionFailedToUsbmuxdError
from access import test_services
import subprocess
import json
import platform


async def identify_devices():
    results = []

    try:
        async with asyncio.timeout(15):
            devices = await list_devices()

    except ConnectionFailedToUsbmuxdError:
        return [{
            "error": "USBMUX_UNAVAILABLE",
            "message": "Could not connect to the local usbmux service"
        }]

    except Exception as error:
        return [{
            "error": type(error).__name__,
            "message": str(error)
        }]

    for device in devices:
        if not device.is_usb:
            continue

        print("UDID:", device.serial)

        result = {
            "udid": device.serial,
            "lockdown_access": False,
            "pair_record_available": None,
            "paired": None,
            "device_information": {},
            "services": [],
            "error": None,
            "close_error": None,
        }

        phase = "connect"

        try:
            async with asyncio.timeout(15):
                connection = await create_using_usbmux(
                    serial=device.serial,
                    connection_type="USB",
                    autopair=False
                )

            # autopair=False verhindert ein neues automatisches
            # Pairing durch diesen Aufruf, nicht durch andere Prozesse
            async with connection as lockdown:

                result["lockdown_access"] = True
                phase = "query"

                print(lockdown.all_values)

                result["pair_record_available"] = (
                    lockdown.pair_record is not None
                )

                result["paired"] = lockdown.paired

                result["device_information"] = lockdown.all_values

                result["services"] = await test_services(lockdown)

                phase = "close"

        except Exception as error:
            print(type(error).__name__, str(error))

            error_info = {
                "type": type(error).__name__,
                "message": str(error)
            }

            if phase == "close":
                result["close_error"] = error_info
            else:
                result["error"] = error_info

        results.append(result)

    return results


def identify_usb_devices():
    command = (
        "ConvertTo-Json -InputObject @("
        "Get-PnpDevice -PresentOnly -ErrorAction Stop | "
        "Where-Object {$_.InstanceId -match '^USB'} | "
        "Select-Object Status,Present,Class,FriendlyName,Service,InstanceId"
        ")"
    )
        
    if platform.system() == "Linux":
        try:
            result = subprocess.run(["lsusb"], capture_output=True, text=True, timeout=30, check=True)
            devices = []

            for line in result.stdout.splitlines():
                devices.append({"InstanceId": line.replace("05ac:", "VID_05AC:"), "description": line})

            return {"devices": devices, "error": None}

        except Exception as error:
            return {"devices": None, "error": {"type": type(error).__name__, "message": str(error)}}

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=30,
            check=True
        )

        return {
            "devices": json.loads(result.stdout),
            "error": None
        }

    except Exception as error:
        return {
            "devices": None,
            "error": {
                "type": type(error).__name__,
                "message": str(error)
            }
        }


if __name__ == "__main__":
    asyncio.run(identify_devices())