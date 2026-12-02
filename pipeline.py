
import subprocess
import sys
import json
from datetime import datetime
import time
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def run_script(script_name):
    """Run a Python script and stop if it fails."""

    logging.info("Starting %s", script_name)

    subprocess.run(
        [sys.executable, script_name],
        check=True
    )

    logging.info("Completed %s successfully", script_name)



def main():
    start_time = time.time()
    started_at = datetime.now().isoformat()

    pipeline_status = "success"
    script_results = []

    scripts = [
        "task1.py",
        "cleaning.py",
        "database_loader.py"
    ]

    try:
        for script in scripts:
            run_script(script)

            script_results.append({
                "script": script,
                "status": "success"
            })

    except subprocess.CalledProcessError as error:
        pipeline_status = "failed"

        failed_script = error.cmd[-1]

        script_results.append({
            "script": failed_script,
            "status": "failed"
        })

        logging.error(
            "Pipeline failed while running %s",
            failed_script
        )

    finally:
        completed_at = datetime.now().isoformat()
        duration = round(time.time() - start_time, 2)

        report = {
            "started_at": started_at,
            "completed_at": completed_at,
            "duration_seconds": duration,
            "pipeline_status": pipeline_status,
            "scripts": script_results
        }

        with open(
            "pipeline_report.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(report, file, indent=4)

        logging.info(
            "Pipeline report saved to pipeline_report.json"
        )


if __name__ == "__main__":
    main()
