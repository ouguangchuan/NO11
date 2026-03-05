"""
测试导入Pipeline类
"""

# 测试从job_hive导入Pipeline
try:
    from job_hive import Pipeline, HiveWork, Job, Group
    print("✓ 成功从job_hive导入Pipeline, HiveWork, Job, Group")
except ImportError as e:
    print(f"✗ 导入失败: {e}")
    exit(1)

# 测试Pipeline类是否存在
try:
    pipeline = Pipeline()
    print(f"✓ 成功创建Pipeline实例: {pipeline}")
except Exception as e:
    print(f"✗ 创建Pipeline实例失败: {e}")
    exit(1)

# 测试pipeline_commit方法是否存在
try:
    from job_hive.queue.redis_queue import RedisQueue
    queue = RedisQueue(name="test_import", host="localhost", port=6379, db=0)
    work = HiveWork(queue=queue)

    # 检查pipeline_commit方法
    if hasattr(work, 'pipeline_commit'):
        print("✓ HiveWork具有pipeline_commit方法")
    else:
        print("✗ HiveWork缺少pipeline_commit方法")
        exit(1)
except Exception as e:
    print(f"✗ 测试pipeline_commit方法失败: {e}")
    exit(1)

print("\n所有导入测试通过！")
