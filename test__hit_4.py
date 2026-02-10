import pytest
import utils

@pytest.mark.parametrize(
    "spark",
    [
        {
            "spark.driver.memory": "1g",
            "spark.memory.offHeap.enabled": "true",
            "spark.memory.offHeap.size": "6g",
            "spark.driver.extraJavaOptions": "-Xlog:gc*:stdout:time,level,tags",
            "cacheStorageLevel": "OFF_HEAP"
        }
    ],
    indirect=True
)
def test(spark):
    utils.k_means(spark)
