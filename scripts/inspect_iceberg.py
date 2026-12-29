"""Read historical Iceberg snapshot and file-count summaries from the JDBC catalog."""

import json
import os
from services.history import inspect


if __name__ == "__main__":
    print(json.dumps(inspect(os.environ["ICEBERG_S3_ENDPOINT"]), indent=2))
