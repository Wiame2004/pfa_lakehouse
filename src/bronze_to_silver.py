from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim, to_date, to_timestamp

spark = SparkSession.builder \
    .appName("BronzeToSilver") \
    .getOrCreate()

# Lecture Bronze
customers = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv("/app/data/bronze/bronze_customers.csv")

orders = spark.read \
    .json("/app/data/bronze/bronze_orders.jsonl")

# Nettoyage Customers
customers_clean = customers.dropDuplicates(["customer_id"]) \
    .withColumn("name", trim(col("name"))) \
    .withColumn("email", lower(trim(col("email")))) \
    .withColumn("country", trim(col("country"))) \
    .withColumn("signup_date", to_date(col("signup_date")))

# Nettoyage Orders
orders_clean = orders.dropDuplicates(["order_id"]) \
    .withColumn("order_date", to_timestamp(col("order_date"))) \
    .withColumn("quantity", col("quantity").cast("int")) \
    .withColumn("price", col("price").cast("double")) \
    .filter(col("quantity") > 0) \
    .filter(col("price") > 0)

# Sauvegarde Silver
customers_clean.write.mode("overwrite").parquet(
    "/app/data/silver/customers"
)

orders_clean.write.mode("overwrite").parquet(
    "/app/data/silver/orders"
)

print("✅ Bronze → Silver terminé avec succès")

spark.stop()