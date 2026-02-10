import pytest
import utils

@pytest.mark.parametrize(
    "spark",
    [
        {
            "spark.driver.memory": "8g",
            "spark.memory.fraction": "0.9",
            "spark.memory.storageFraction": "0.9"
        }
    ],
    indirect=True
)
def test(spark):
    utils.k_means(spark)
