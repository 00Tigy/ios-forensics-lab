import json
import csv
from pathlib import Path

results_path = Path(__file__).resolve().parent / "results"


def get_status(value):
    if value is True:
        return "SUCCESS"
    elif value is False:
        return "FAILED"
    else:
        return "NOT_TESTED"


def get_close_error_status(result, access_key):
    """
    Fehler beim Schließen separat auswerten,
    ohne einen erfolgreichen Lesezugriff umzudeuten.
    """

    if "close_error" not in result:
        # Alte JSON-Dateien ohne diese Information
        return "NOT_RECORDED"

    if result["close_error"] is not None:
        return result["close_error"]["type"]

    if not result[access_key]:
        return "NOT_TESTED"

    return "NONE"


def evaluate_results():
    results = {}

    for path in sorted(results_path.glob("scan_*.json")):

        with open(path, "r", encoding="utf-8") as file:
            experiment = json.load(file)

        experiment_name = (
            experiment["host_status"]
            + "_"
            + experiment["device_state"]
            + "_"
            + path.stem
        )

        current_result = {}
        results[experiment_name] = current_result

        usb_devices = experiment["usb_detection"]

        if usb_devices["error"] is not None:
            current_result["USB"] = "HOST_ERROR"

        else:
            apple_devices = [
                device
                for device in usb_devices["devices"]
                if "VID_05AC" in device["InstanceId"].upper()
            ]

            current_result["USB"] = get_status(bool(apple_devices))

        devices = experiment["results"]

        if not devices:
            current_result["USBMUX"] = "NO_DEVICE"
            continue

        if "udid" not in devices[0]:
            current_result["USBMUX"] = devices[0]["error"]
            continue

        if len(devices) != 1:
            current_result["USBMUX"] = "MULTIPLE_DEVICES"
            continue

        current_result["USBMUX"] = "SUCCESS"

        device = devices[0]


        current_result["Lockdown"] = get_status(
            device["lockdown_access"]
        )

        current_result["Lockdown Close Error"] = (
            get_close_error_status(device, "lockdown_access")
        )

        current_result["Lockdown Operation Error"] = (
            device["error"]["type"]
            if device["lockdown_access"] and device["error"] is not None
            else "NONE"
        )

        if not device["lockdown_access"]:

            if device["error"] is not None:
                current_result["Lockdown"] = device["error"]["type"]

            continue


        current_result["Pairing Record"] = get_status(
            device["pair_record_available"]
        )

        current_result["Paired"] = get_status(
            device["paired"]
        )

        current_result["Device Information"] = get_status(
            bool(device["device_information"])
        )


        for service in device["services"]:

            service_name = service["service"]

            current_result[service_name + " Access"] = get_status(
                service["service_access"]
            )

            current_result[service_name + " Read"] = get_status(
                service["read_access"]
            )

            # FIX: Schließfehler als eigene Capability erfassen
            current_result[service_name + " Close Error"] = (
                get_close_error_status(service, "service_access")
            )

            if not service["service_access"]:
                current_result[service_name + " Read"] = "NOT_TESTED"

            if service["error"] is not None:

                if not service["service_access"]:
                    current_result[service_name + " Access"] = (
                        service["error"]["type"]
                    )

                elif not service["read_access"]:
                    current_result[service_name + " Read"] = (
                        service["error"]["type"]
                    )

    return results


def save_evaluation(results):

    capabilities = [
        "USB",
        "USBMUX",
        "Lockdown",
        "Lockdown Operation Error",
        "Lockdown Close Error",
        "Pairing Record",
        "Paired",
        "Device Information",
        "AFC Access",
        "AFC Read",
        "AFC Close Error",
        "InstallationProxy Access",
        "InstallationProxy Read",
        "InstallationProxy Close Error",
        "DiagnosticsRelay Access",
        "DiagnosticsRelay Read",
        "DiagnosticsRelay Close Error"
    ]

    results_path.mkdir(exist_ok=True)

    with open(
        results_path / "evaluation.csv",
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.writer(file, delimiter=";")

        writer.writerow(
            ["Capability"] + list(results.keys())
        )

        for capability in capabilities:

            row = [capability]

            for experiment in results:
                row.append(
                    results[experiment].get(
                        capability,
                        "NOT_TESTED"
                    )
                )

            writer.writerow(row)


if __name__ == "__main__":
    results = evaluate_results()
    save_evaluation(results)