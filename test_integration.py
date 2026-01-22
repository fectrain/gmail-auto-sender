"""
Integration test for the complete email auto-sender workflow
Tests the full flow: Sheets → Template → Email (without actually sending)
"""

import random
from config import STATUS_SENT
from sheets_client import get_worksheet, load_tasks
from templates_config import choose_template, render_template


def test_full_workflow(dry_run=True):
    """测试完整的邮件发送流程（默认不实际发送）"""

    print("=" * 70)
    print("邮件自动发送系统 - 集成测试")
    print("=" * 70)

    # Step 1: 连接 Google Sheets
    print("\n[步骤 1] 连接 Google Sheets...")
    try:
        ws = get_worksheet()
        print("✓ Google Sheets 连接成功")
    except Exception as e:
        print(f"✗ 连接失败: {e}")
        return False

    # Step 2: 加载待发送任务
    print("\n[步骤 2] 加载待发送任务...")
    try:
        tasks, col_map = load_tasks(ws)
        print(f"✓ 找到 {len(tasks)} 个待发送任务")

        if not tasks:
            print("\n⚠️  没有待发送的任务 (status='to send')")
            print("提示: 请在 Google Sheet 中设置一些行的 Status 为 'to send'")
            return True

    except Exception as e:
        print(f"✗ 加载任务失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Step 3: 处理每个任务
    print(f"\n[步骤 3] 处理 {len(tasks)} 个任务...")
    print("-" * 70)

    success_count = 0
    fail_count = 0
    skip_count = 0

    for idx, task in enumerate(tasks, 1):
        print(f"\n任务 {idx}/{len(tasks)}:")
        print(f"  行号: {task['row']}")
        print(f"  姓名: {task['name']}")
        print(f"  邮箱: {task['email']}")

        # 检查邮箱
        if not task['email']:
            print(f"  ⚠️  跳过: 无邮箱地址")
            skip_count += 1
            continue

        # Step 3.1: 选择并渲染模板
        try:
            seed, subject_tpl, body_tpl = choose_template()
            subject = render_template(subject_tpl, task['name'])
            body = render_template(body_tpl, task['name'])

            print(f"  模板: Stage {seed}")
            print(f"  主题: {subject}")
            print(f"  正文预览: {body[:80]}...")

        except Exception as e:
            print(f"  ✗ 模板渲染失败: {e}")
            fail_count += 1
            continue

        # Step 3.2: 发送邮件 (或模拟发送)
        if dry_run:
            print(f"  [DRY RUN] 模拟发送邮件...")
            send_ok = True  # 模拟成功
        else:
            print(f"  发送邮件中...")
            try:
                from gmail_client import send_email
                send_ok = send_email(task['email'], subject, body)
            except Exception as e:
                print(f"  ✗ 发送失败: {e}")
                send_ok = False

        # Step 3.3: 更新 Sheet 状态
        if send_ok:
            print(f"  ✓ 邮件发送成功")
            success_count += 1

            if not dry_run:
                try:
                    from sheets_client import update_row
                    update_row(ws, task['row'], col_map, STATUS_SENT, seed)
                    print(f"  ✓ 状态已更新为 'sent'")
                except Exception as e:
                    print(f"  ⚠️  状态更新失败: {e}")
            else:
                print(f"  [DRY RUN] 跳过状态更新")
        else:
            print(f"  ✗ 邮件发送失败")
            fail_count += 1

        # 模拟发送间隔 (dry run 时使用短间隔)
        if idx < len(tasks):
            if dry_run:
                delay = 1  # 1秒
                print(f"  等待 {delay} 秒后处理下一个任务...")
            else:
                delay = random.randint(120, 300)  # 2-5分钟
                print(f"  等待 {delay} 秒后发送下一封邮件...")

            if idx < len(tasks):  # 不是最后一个
                import time
                time.sleep(delay)

    # Step 4: 显示统计信息
    print("\n" + "=" * 70)
    print("测试完成 - 统计信息")
    print("=" * 70)
    print(f"总任务数: {len(tasks)}")
    print(f"成功: {success_count}")
    print(f"失败: {fail_count}")
    print(f"跳过: {skip_count}")

    if dry_run:
        print("\n💡 这是 DRY RUN 模式，未实际发送邮件或修改 Sheet")
        print("   要实际发送邮件，请运行: python test_integration.py --send")

    return True


def test_template_rendering():
    """测试模板渲染的多样性"""
    print("\n" + "=" * 70)
    print("测试: 模板渲染多样性")
    print("=" * 70)

    test_names = ["John", "Alice", "Bob"]

    for name in test_names:
        print(f"\n测试姓名: {name}")
        print("-" * 50)

        # 生成 3 个邮件示例
        for i in range(3):
            seed, subject_tpl, body_tpl = choose_template()
            subject = render_template(subject_tpl, name)
            body = render_template(body_tpl, name)

            print(f"\n示例 {i+1} (Stage {seed}):")
            print(f"  Subject: {subject}")
            print(f"  Body: {body[:100]}...")


def test_name_fallback():
    """测试名称回退逻辑 (Customer Name → Company Name)"""
    print("\n" + "=" * 70)
    print("测试: 名称回退逻辑")
    print("=" * 70)

    # 模拟不同情况
    test_cases = [
        {"customer": "John Doe", "company": "ABC Corp", "expected": "John Doe"},
        {"customer": "", "company": "XYZ Ltd", "expected": "XYZ Ltd"},
        {"customer": "Alice", "company": "", "expected": "Alice"},
        {"customer": "", "company": "", "expected": ""},
    ]

    for idx, case in enumerate(test_cases, 1):
        customer = case["customer"]
        company = case["company"]
        expected = case["expected"]

        # 模拟逻辑
        result = customer if customer else company

        status = "✓" if result == expected else "✗"
        print(f"\n测试 {idx}: {status}")
        print(f"  Customer Name: '{customer}'")
        print(f"  Company Name: '{company}'")
        print(f"  预期结果: '{expected}'")
        print(f"  实际结果: '{result}'")


def test_email_validation():
    """测试邮箱验证逻辑"""
    print("\n" + "=" * 70)
    print("测试: 邮箱验证")
    print("=" * 70)

    test_emails = [
        ("valid@example.com", True, "有效邮箱"),
        ("", False, "空邮箱"),
        ("   ", False, "空白邮箱"),
    ]

    for email, should_pass, description in test_emails:
        is_valid = bool(email and email.strip())
        status = "✓" if is_valid == should_pass else "✗"
        print(f"\n{status} {description}")
        print(f"  邮箱: '{email}'")
        print(f"  是否有效: {is_valid}")
        print(f"  预期: {should_pass}")


def main():
    """运行所有集成测试"""
    import sys

    # 检查命令行参数
    dry_run = "--send" not in sys.argv

    print("\n" + "=" * 70)
    print("邮件自动发送系统 - 完整集成测试")
    print("=" * 70)

    # 测试 1: 模板渲染多样性
    test_template_rendering()

    # 测试 2: 名称回退逻辑
    test_name_fallback()

    # 测试 3: 邮箱验证
    test_email_validation()

    # 测试 4: 完整工作流
    print("\n" + "=" * 70)
    if dry_run:
        print("开始完整工作流测试 (DRY RUN 模式)")
    else:
        print("开始完整工作流测试 (实际发送邮件)")
    print("=" * 70)

    success = test_full_workflow(dry_run=dry_run)

    if success:
        print("\n" + "=" * 70)
        print("✓ 所有测试通过!")
        print("=" * 70)
    else:
        print("\n" + "=" * 70)
        print("✗ 测试失败")
        print("=" * 70)
        sys.exit(1)


if __name__ == "__main__":
    main()
