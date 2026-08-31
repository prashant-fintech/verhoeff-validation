"""The quarantine pattern: Verhoeff validation at the ingestion edge.

Splits an incoming customer feed into a clean stream and a quarantine
stream with a structured reason code per rejected row. The quarantine
stream carries only the MASKED number — the raw value must never land
in a reject table or a log line.

Run with any local Spark:  spark-submit spark_example.py <input.csv>
"""

import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, StructField, StructType

from aadhaar import mask, validate_aadhaar

RESULT_SCHEMA = StructType(
    [
        StructField("is_valid", StringType(), nullable=False),
        StructField("reason", StringType(), nullable=False),
        StructField("masked", StringType(), nullable=False),
    ]
)


@F.udf(returnType=RESULT_SCHEMA)
def check_aadhaar(raw: str):
    if raw is None:
        return ("false", "null_value", "")
    is_valid, reason = validate_aadhaar(raw)
    return (str(is_valid).lower(), reason, mask(raw))


def main(input_path: str) -> None:
    spark = SparkSession.builder.appName("aadhaar-validation").getOrCreate()

    incoming = spark.read.option("header", True).csv(input_path)

    checked = incoming.withColumn("check", check_aadhaar(F.col("aadhaar")))

    clean = checked.filter(F.col("check.is_valid") == "true").drop("check")

    quarantine = (
        checked.filter(F.col("check.is_valid") == "false")
        .withColumn("reject_reason", F.col("check.reason"))
        .withColumn("aadhaar_masked", F.col("check.masked"))
        .drop("check", "aadhaar")  # the raw value stops here
    )

    clean.write.mode("overwrite").parquet("out/clean")
    quarantine.write.mode("overwrite").parquet("out/quarantine")

    reason_counts = quarantine.groupBy("reject_reason").count()
    reason_counts.show(truncate=False)


if __name__ == "__main__":
    main(sys.argv[1])
