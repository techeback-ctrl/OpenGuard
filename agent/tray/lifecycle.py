"""UI-thread-only polling cleanup; workers receive plain data, never Tk widgets."""
from concurrent.futures import ThreadPoolExecutor


def panel_executor(panel, shared):
    """Standalone panels own a worker. Only the window owns a shared worker."""
    panel.shared_executor = shared is not None
    return shared if shared is not None else ThreadPoolExecutor(max_workers=1)


def dispose_polling(panel,executor):
    if panel.closed:
        return False
    panel.closed=True
    job,panel.job=panel.job,None
    if job is not None:
        panel.parent.after_cancel(job)
    # In-flight IPC is bounded by the existing transport timeouts. Do not
    # block the UI thread waiting for it, and never consume its late result.
    future, panel.future = panel.future, None
    if future is not None:
        future.cancel()
    if not getattr(panel, "shared_executor", False):
        executor.shutdown(wait=False,cancel_futures=True)
    return True
