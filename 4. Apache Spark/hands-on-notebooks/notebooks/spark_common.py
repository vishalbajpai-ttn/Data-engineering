"""Shared helpers for hands-on PySpark notebooks."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from urllib.parse import urlparse

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pyspark.sql import SparkSession


def _prepend_spark_python_path() -> None:
    """Use SPARK_HOME when PySpark is not installed via pip (Jupyter Docker image)."""
    spark_home = os.environ.get("SPARK_HOME")
    if not spark_home:
        return
    root = Path(spark_home)
    py_dir = root / "python"
    lib = py_dir / "lib"
    py4j = sorted(lib.glob("py4j-*-src.zip"))
    if not py_dir.is_dir() or not py4j:
        return
    for entry in (str(py4j[0]), str(py_dir)):
        if entry not in sys.path:
            sys.path.insert(0, entry)


_prepend_spark_python_path()

from pyspark.sql import SparkSession  # noqa: E402


def repo_root() -> Path:
    """hands-on-notebooks/ (parent of notebooks/)."""
    return Path(__file__).resolve().parent.parent


def data_path(filename: str) -> str:
    base = os.environ.get("SPARK_DATA_DIR")
    root = Path(base) if base else repo_root() / "data"
    return str(root / filename)


def ui_url_for_browser(spark: SparkSession) -> str:
    """URL to open on the host machine (Docker publishes this port to localhost)."""
    raw = spark.sparkContext.uiWebUrl or ""
    port = os.environ.get("SPARK_UI_PORT", "4040")
    if raw:
        parsed = urlparse(raw)
        if parsed.port:
            port = str(parsed.port)
    host = os.environ.get("SPARK_UI_BROWSER_HOST", "localhost")
    return f"http://{host}:{port}"


def get_spark(app_name: str = "hands-on-pyspark") -> SparkSession:
    master = os.environ.get("SPARK_MASTER", "local[*]")
    warehouse = repo_root() / "spark-warehouse"
    warehouse.mkdir(exist_ok=True)

    bind_address = os.environ.get("SPARK_DRIVER_BIND_ADDRESS", "0.0.0.0")
    # localhost → notebook prints a URL that works on your Mac via Docker port mapping
    driver_host = os.environ.get("SPARK_DRIVER_HOST", "localhost")

    builder = (
        SparkSession.builder.appName(app_name)
        .master(master)
        .config("spark.sql.warehouse.dir", str(warehouse))
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.driver.bindAddress", bind_address)
        .config("spark.driver.host", driver_host)
    )

    ui_port = os.environ.get("SPARK_UI_PORT")
    if ui_port:
        builder = builder.config("spark.ui.port", ui_port)

    reverse = os.environ.get("SPARK_UI_REVERSE_PROXY", "").lower() in ("1", "true", "yes")
    if reverse:
        proxy_url = os.environ.get(
            "SPARK_UI_REVERSE_PROXY_URL",
            f"http://{driver_host}:{ui_port or '4040'}",
        )
        builder = builder.config("spark.ui.reverseProxy", "true").config(
            "spark.ui.reverseProxyUrl", proxy_url
        )

    return builder.getOrCreate()


def stop_spark(spark: SparkSession | None) -> None:
    if spark is not None:
        spark.stop()