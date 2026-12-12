"""UI-thread-only polling cleanup; workers receive plain data, never Tk widgets."""


def dispose_polling(panel,executor):
    if panel.closed:
        return False
    panel.closed=True
    job,panel.job=panel.job,None
    if job is not None:
        panel.parent.after_cancel(job)
    # In-flight IPC is bounded by the existing transport timeouts. Do not
    # block the UI thread waiting for it, and never consume its late result.
    panel.future=None
    executor.shutdown(wait=False,cancel_futures=True)
    return True
