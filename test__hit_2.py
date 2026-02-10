import pytest

import utils

@pytest.mark.parametrize(
    "spark",
    [
        {
            "spark.driver.memory": "14g",
            "spark.driver.extraJavaOptions": "-Xlog:gc*:stdout:time,level,tags",
            "logLevel": "DEBUG"
        }
    ],
    indirect=True
)
def test(spark):
    utils.k_means(spark)
