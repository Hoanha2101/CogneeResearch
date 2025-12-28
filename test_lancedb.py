import lancedb

db = lancedb.connect(
  uri="db://smart-shop-bm50t4",
  api_key="sk_EVZ5MELSJBBGZNPWBGGGBMLCSCIDQM7GUQKQCMPG75N4QIJVMVXQ====",
  region="us-east-1"
)
print(db)