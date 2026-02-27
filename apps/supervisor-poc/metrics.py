from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict

import psutil


def _gpu_metrics() -> Dict[str, Any]:
    try:
        import pynvml  # type: ignore
    except Exception:
        return {"available": False, "detail": "pynvml not available"}

    try:
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        gpus = []
        for index in range(device_count):
            handle = pynvml.nvmlDeviceGetHandleByIndex(index)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            gpus.append(
                {
                    "index": index,
                    "name": pynvml.nvmlDeviceGetName(handle).decode("utf-8", "ignore"),
                    "memory_total": mem.total,
                    "memory_used": mem.used,
                    "utilization_gpu": util.gpu,
                    "utilization_mem": util.memory,
                }
            )
        return {"available": True, "gpus": gpus}
    except Exception as exc:  # pragma: no cover - runtime dependent
        return {"available": False, "detail": str(exc)}
    finally:
        try:
            pynvml.nvmlShutdown()
        except Exception:
            pass


def sample_system_metrics() -> Dict[str, Any]:
    cpu_percent = psutil.cpu_percent(interval=0.2)
    mem = psutil.virtual_memory()
    root_path = Path.cwd().anchor or "/"
    disk = psutil.disk_usage(root_path)
    net = psutil.net_io_counters()
    return {
        "ts": time.time(),
        "cpu_percent": cpu_percent,
        "memory": {
            "total": mem.total,
            "available": mem.available,
            "used": mem.used,
            "percent": mem.percent,
        },
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent,
        },
        "network": {
            "bytes_sent": net.bytes_sent,
            "bytes_recv": net.bytes_recv,
            "packets_sent": net.packets_sent,
            "packets_recv": net.packets_recv,
        },
        "gpu": _gpu_metrics(),
    }
