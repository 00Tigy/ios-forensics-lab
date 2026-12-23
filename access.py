import asyncio
from pymobiledevice3.services.afc import AfcService
from pymobiledevice3.services.installation_proxy import InstallationProxyService
from pymobiledevice3.services.diagnostics import DiagnosticsService


async def test_services(lockdown):
    results = []

    result = {
        "service": "AFC",
        "service_access": False,
        "read_access": False,
        "data": None,
        "error": None,
        "close_error": None
    }

    phase = "connect"

    try:
        async with asyncio.timeout(15):
            async with AfcService(lockdown) as afc:

                result["service_access"] = True

                phase = "read"

                # AFC-Freigabebereich, kein vollständiges iOS-Dateisystem
                result["data"] = await afc.listdir("/")

                result["read_access"] = True

                phase = "close"

    except Exception as error:
        error_info = {
            "type": type(error).__name__,
            "message": str(error)
        }

        if phase == "close":
            result["close_error"] = error_info
        else:
            result["error"] = error_info

    results.append(result)

    result = {
        "service": "InstallationProxy",
        "service_access": False,
        "read_access": False,
        "data": None,
        "error": None,
        "close_error": None
    }

    phase = "connect"

    try:
        async with asyncio.timeout(15):
            async with InstallationProxyService(lockdown) as installation_proxy:

                result["service_access"] = True

                phase = "read"

                # Installierte Anwendungen und Metadaten
                result["data"] = await installation_proxy.get_apps()

                result["read_access"] = True

                phase = "close"

    except Exception as error:
        error_info = {
            "type": type(error).__name__,
            "message": str(error)
        }

        if phase == "close":
            result["close_error"] = error_info
        else:
            result["error"] = error_info

    results.append(result)

    result = {
        "service": "DiagnosticsRelay",
        "service_access": False,
        "read_access": False,
        "data": None,
        "error": None,
        "close_error": None
    }

    phase = "connect"

    try:
        async with asyncio.timeout(15):
            async with DiagnosticsService(lockdown) as diagnostics:

                result["service_access"] = True

                phase = "read"

                result["data"] = await diagnostics.info()

                result["read_access"] = True

                phase = "close"

    except Exception as error:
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