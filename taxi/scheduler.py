"""Run the pipeline immediately and repeat at a configurable interval."""
import os
import time
from .pipeline import main


def schedule():
    interval = int(os.getenv('SCHEDULE_INTERVAL_SECONDS', '86400'))
    if interval <= 0:
        raise ValueError('Schedule interval must be positive')
    while True:
        try:
            main()
        except Exception as exc:
            print(f'Run failed: {exc}', flush=True)
        print(f'Next run in {interval} seconds', flush=True)
        time.sleep(interval)


if __name__ == '__main__':
    schedule()
