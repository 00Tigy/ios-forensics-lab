import asyncio
import time
import platform
from importlib.metadata import version
from datetime import datetime, timezone
from pprint import pprint
from logger import save_results
from identifikation import identify_devices, identify_usb_devices


async def main():

    host_status = input("Host status (trusted/unknown): ")
    device_state = input("Device state (unlocked/AFU/BFU): ")
    notes = input("Additional notes: ")
    start = time.monotonic()
    timestamp = datetime.now(timezone.utc).isoformat()

    usb_results = identify_usb_devices()
    results = await identify_devices()

    experiment = {
        "timestamp": timestamp,
        "host_status": host_status,
        "device_state": device_state,
        "operating_system": platform.platform(),
        "python_version": platform.python_version(),
        "pymobiledevice3_version": version("pymobiledevice3"),
        "duration_seconds": round(time.monotonic() - start, 3),     # Zeitmessung
        "notes": notes,
        "usb_detection": usb_results,
        "results": results
    }

    pprint(experiment)
    save_results(experiment)


if __name__ == "__main__":
    asyncio.run(main())