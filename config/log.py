import logging


class RequestFormatter(logging.Formatter):
    """Report failures without logging URLs, request data or database exceptions."""

    def format(self, record):
        status = getattr(record, "status_code", "-")
        kind = record.exc_info[0].__name__ if record.exc_info and record.exc_info[0] else "-"
        return f"{self.formatTime(record)} {record.levelname} {record.name} status={status} error={kind}"
