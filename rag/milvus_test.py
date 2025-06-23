from pymilvus import connections, utility

try:
    connections.connect("default", host="localhost", port="19530")
    print("✅ Milvus连接成功！")
    print("当前已有集合：", utility.list_collections())
except Exception as e:
    print("❌ 无法连接 Milvus：", e)