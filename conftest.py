import pytest
from pyspark.sql import SparkSession

# -------------------------------------------------------------------
# Pytest Spark session fixture
# -------------------------------------------------------------------
@pytest.fixture
def spark(request):
    """
    Create and yield a SparkSession configured specifically for each test.

    This fixture supports parametrization via ``@pytest.mark.parametrize`` with
    ``indirect=True``. Any dictionary passed as the parameter is interpreted as a
    set of Spark configuration options and applied to the session builder.

    Parameters
    ----------
    request : pytest.FixtureRequest
        Provides access to parameters supplied through indirect parametrization.

    Yields
    ------
    SparkSession
        A configured Spark session available for use within a test.

    Notes
    -----
    - The session is automatically stopped after the test finishes.
    - If the test supplies a ``logLevel`` Spark config, SparkContext will be
      updated to use that log level (e.g., DEBUG, INFO, WARN).
    """

    # Retrieve custom Spark configuration passed via parametrize(..., indirect=True)
    config = getattr(request, "param", {})

    # Initialize the builder; test name–based app names can be added via pytest hooks
    builder = SparkSession.builder

    # Apply user-specified Spark configuration key/value pairs
    for key, value in config.items():
        builder = builder.config(key, value)

    # Create or reuse the Spark session
    spark = builder.getOrCreate()

    # Optionally set Spark log level if provided via configuration
    log_level = spark.conf.get("logLevel", None)
    if log_level:
        spark.sparkContext.setLogLevel(log_level)

    yield spark

    # Clean up after test execution
    spark.stop()
