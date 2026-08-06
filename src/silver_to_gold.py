from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum, count, avg, to_date, month, year

spark = SparkSession.builder \
    .appName("SilverToGold") \
    .getOrCreate()

orders = spark.read.parquet("/app/data/silver/orders")
customers = spark.read.parquet("/app/data/silver/customers")

# Table Gold 1 : table de faits commandes
fact_orders = orders.join(customers, on="customer_id", how="left") \
    .withColumn("total_amount", col("quantity") * col("price")) \
    .withColumn("order_day", to_date(col("order_date"))) \
    .withColumn("order_month", month(col("order_date"))) \
    .withColumn("order_year", year(col("order_date")))

# Table Gold 2 : dimension clients
dim_customers = customers

# Table Gold 3 : performance par produit
product_sales = fact_orders.groupBy("product") \
    .agg(
        count("order_id").alias("total_orders"),
        sum("quantity").alias("total_quantity"),
        sum("total_amount").alias("revenue"),
        avg("price").alias("avg_price")
    )

# Table Gold 4 : ventes journalières
daily_sales = fact_orders.groupBy("order_day") \
    .agg(
        count("order_id").alias("total_orders"),
        sum("total_amount").alias("daily_revenue")
    )

fact_orders.write.mode("overwrite").parquet("/app/data/gold/fact_orders")
dim_customers.write.mode("overwrite").parquet("/app/data/gold/dim_customers")
product_sales.write.mode("overwrite").parquet("/app/data/gold/product_sales")
daily_sales.write.mode("overwrite").parquet("/app/data/gold/daily_sales")

print("✅ Silver → Gold terminé avec succès")

spark.stop()