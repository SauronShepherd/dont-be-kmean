import pytest
import utils

@pytest.mark.parametrize(
    "spark",
    [
        {"spark.driver.memory": "4g"},
        {"spark.driver.memory": "8g"},
        {"spark.driver.memory": "14g"}
    ],
    indirect=True
)
def test(spark):
    utils.k_means(spark)
