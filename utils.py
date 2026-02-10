import random

from pyspark import StorageLevel
from pyspark.ml.linalg import SparseVector
from pyspark.ml.clustering import KMeans

# -------------------------
# K-Means Synthetic Load Test
# -------------------------

VOCAB_SIZE = 1_000          # Dimensionality of each sparse feature vector
DOCS = 10_000_000           # Total number of synthetic documents to generate
AVG_TERMS = 50              # Average number of non-zero entries per document
NUM_SLICES = 200            # Number of RDD partitions used for data generation
K = 200                     # Number of clusters for KMeans
MAX_ITER = 20               # Maximum number of KMeans iterations
SEED = 42                   # Fixed random seed (also Elvis’s age at death)

def to_mb(b):
    """Convert bytes to a rounded megabyte value."""
    return round(b / 1024 / 1024, 2)


def k_means(spark):
    """
    Build a large synthetic sparse dataset and run K-Means as a stress test.

    The dataset is generated deterministically: each partition initializes a
    local Random instance using a seed derived from the global SEED and the
    partition index, ensuring reproducibility while keeping partitions independent.
    """

    def partition_generator(partition_index, iterator):
        """
        Generate sparse vectors for a given partition.

        A local RNG is created using SEED + partition_index, guaranteeing that:
        - Each partition generates different data.
        - Data generation remains stable across runs.
        """
        rng = random.Random(SEED + partition_index)

        for _ in iterator:
            # Select AVG_TERMS random positions out of VOCAB_SIZE
            indices = rng.sample(range(VOCAB_SIZE), AVG_TERMS)

            # Assign a random float value to each selected position
            values = [rng.random() for _ in indices]

            # Construct a SparseVector and wrap it as a tuple for DataFrame conversion
            yield (SparseVector(VOCAB_SIZE, dict(zip(indices, values))),)

    # Create an RDD of DOCS elements and generate features per partition
    rdd = spark.sparkContext.range(0, DOCS, numSlices=NUM_SLICES)

    df = rdd.mapPartitionsWithIndex(partition_generator).toDF(["features"])

    # Optionally persist the dataset if the Spark config specifies a storage level
    cache_storage_level = spark.conf.get("cacheStorageLevel", None)
    if cache_storage_level:
        # Uses dynamic lookup from StorageLevel (e.g., "MEMORY_ONLY", "MEMORY_AND_DISK")
        df.persist(getattr(StorageLevel, cache_storage_level))

    # Configure and run KMeans — this triggers the actual computation
    kmeans = KMeans(k=K, maxIter=MAX_ITER, seed=SEED)
    kmeans.fit(df)
