"""Event time vs processing time with watermarks."""
from datetime import datetime, timezone, timedelta

class EventTimeHandler:
    def __init__(self, max_lateness_seconds=5):
        self.watermark = datetime(1970, 1, 1, tzinfo=timezone.utc)
        self.max_lateness = timedelta(seconds=max_lateness_seconds)

    def is_late(self, event_time):
        return event_time < self.watermark - self.max_lateness

    def update_watermark(self, event_time):
        if event_time > self.watermark:
            self.watermark = event_time
