"""
测试Pipeline功能的示例脚本
"""
from job_hive import Pipeline
from job_hive.job import Job


# 定义一些示例任务函数
def add_one(x):
    """给输入加1"""
    result = x + 1
    print(f"add_one({x}) = {result}")
    return result


def multiply_by_two(x):
    """将输入乘以2"""
    result = x * 2
    print(f"multiply_by_two({x}) = {result}")
    return result


def to_string(x):
    """将输入转换为字符串"""
    result = f"Result: {x}"
    print(f"to_string({x}) = {result}")
    return result


def return_tuple(x):
    """返回一个tuple"""
    return (x, x + 1)


def sum_two(x, y):
    """求两个数的和"""
    result = x + y
    print(f"sum_two({x}, {y}) = {result}")
    return result


def test_pipeline_basic():
    """测试Pipeline基本功能"""
    print("=" * 50)
    print("测试Pipeline基本功能")
    print("=" * 50)

    # 创建Job实例
    job1 = Job(add_one, 5)
    job2 = Job(multiply_by_two, 0)
    job3 = Job(to_string, "")

    # 创建Pipeline
    pipeline = Pipeline(job1, job2, job3)

    print(f"Pipeline ID: {pipeline.pipeline_id}")
    print(f"Pipeline jobs count: {len(pipeline)}")
    print(f"Pipeline jobs: {pipeline.jobs}")

    # 设置初始参数并执行
    pipeline.set_initial_params(5)
    result = pipeline.execute()

    print(f"\nPipeline execution result: {result}")
    print(f"Expected: Result: 12")  # (5 + 1) * 2 = 12, then "Result: 12"

    return result == "Result: 12"


def test_pipeline_with_tuple_result():
    """测试Pipeline处理tuple返回值的场景"""
    print("\n" + "=" * 50)
    print("测试Pipeline处理tuple返回值")
    print("=" * 50)

    job1 = Job(return_tuple, 5)
    job2 = Job(sum_two, 0, 0)

    pipeline = Pipeline(job1, job2)
    pipeline.set_initial_params(5)

    result = pipeline.execute()
    print(f"Pipeline execution result: {result}")
    print(f"Expected: 11")  # 5 + 6 = 11

    return result == 11


def test_pipeline_context_manager():
    """测试Pipeline上下文管理器"""
    print("\n" + "=" * 50)
    print("测试Pipeline上下文管理器")
    print("=" * 50)

    job1 = Job(add_one, 1)
    job2 = Job(multiply_by_two, 0)

    pipeline = Pipeline(job1, job2)

    with pipeline:
        pipeline.set_initial_params(3)
        print(f"Pipeline locked inside context: {pipeline.lock}")

    print(f"Pipeline locked after context: {pipeline.lock}")

    # 测试重复提交应该抛出异常
    try:
        with pipeline:
            pass
        print("错误：应该抛出RuntimeError")
        return False
    except RuntimeError as e:
        print(f"正确抛出异常: {e}")
        return True


def test_pipeline_properties():
    """测试Pipeline属性方法"""
    print("\n" + "=" * 50)
    print("测试Pipeline属性方法")
    print("=" * 50)

    job1 = Job(add_one, 1)
    job2 = Job(multiply_by_two, 2)
    job3 = Job(to_string, "test")

    pipeline = Pipeline(job1, job2, job3)

    print(f"First job: {pipeline.first_job}")
    print(f"Last job: {pipeline.last_job}")
    print(f"Is job1 first: {pipeline.is_first_job(job1)}")
    print(f"Is job1 last: {pipeline.is_last_job(job1)}")
    print(f"Is job3 first: {pipeline.is_first_job(job3)}")
    print(f"Is job3 last: {pipeline.is_last_job(job3)}")
    print(f"Next job of job1: {pipeline.get_next_job(job1)}")
    print(f"Next job of job2: {pipeline.get_next_job(job2)}")
    print(f"Next job of job3: {pipeline.get_next_job(job3)}")

    return (pipeline.is_first_job(job1) and
            pipeline.is_last_job(job3) and
            pipeline.get_next_job(job3) is None)


def test_empty_pipeline():
    """测试空Pipeline"""
    print("\n" + "=" * 50)
    print("测试空Pipeline")
    print("=" * 50)

    pipeline = Pipeline()

    result = pipeline.execute()
    print(f"Empty pipeline result: {result}")

    return result is None


def test_pipeline_add_task():
    """测试动态添加任务"""
    print("\n" + "=" * 50)
    print("测试动态添加任务")
    print("=" * 50)

    job1 = Job(add_one, 0)
    pipeline = Pipeline(job1)

    print(f"Initial jobs count: {len(pipeline)}")

    job2 = Job(multiply_by_two, 0)
    pipeline.add_task(job2)

    print(f"After add_task jobs count: {len(pipeline)}")

    pipeline.set_initial_params(5)
    result = pipeline.execute()

    print(f"Pipeline execution result: {result}")
    print(f"Expected: 12")  # (5 + 1) * 2 = 12

    return result == 12


def main():
    print("开始Pipeline功能测试...\n")

    tests = [
        ("基本功能", test_pipeline_basic),
        ("Tuple返回值", test_pipeline_with_tuple_result),
        ("上下文管理器", test_pipeline_context_manager),
        ("属性方法", test_pipeline_properties),
        ("空Pipeline", test_empty_pipeline),
        ("动态添加任务", test_pipeline_add_task),
    ]

    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"测试 '{name}' 失败: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))

    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    for name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{name}: {status}")

    passed = sum(1 for _, success in results if success)
    print(f"\n总计: {passed}/{len(results)} 个测试通过")


if __name__ == "__main__":
    main()
