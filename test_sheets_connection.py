"""
Test script to verify Google Sheets connection and data reading
"""

from config import GOOGLE_SHEET_ID, GOOGLE_SHEET_ADDR, extract_spreadsheet_id
from sheets_client import get_worksheet, load_tasks


def test_config_parsing():
    """测试配置解析"""
    print("=" * 70)
    print("测试 1: 配置解析")
    print("=" * 70)

    print(f"\nGoogle Sheet 地址:")
    print(f"  {GOOGLE_SHEET_ADDR}")

    extracted_id = extract_spreadsheet_id(GOOGLE_SHEET_ADDR)
    print(f"\n提取的 Spreadsheet ID:")
    print(f"  {extracted_id}")

    print(f"\n当前使用的 Spreadsheet ID:")
    print(f"  {GOOGLE_SHEET_ID}")

    if GOOGLE_SHEET_ID == "PUT_YOUR_SHEET_ID_HERE":
        print("\n❌ 错误: 未能解析 Spreadsheet ID!")
        return False
    elif extracted_id != GOOGLE_SHEET_ID:
        print(f"\n⚠️  警告: 提取的ID与配置的ID不一致")
        print(f"  提取: {extracted_id}")
        print(f"  配置: {GOOGLE_SHEET_ID}")

    print("\n✓ 配置解析成功")
    return True


def test_sheet_connection():
    """测试 Google Sheets 连接"""
    print("\n" + "=" * 70)
    print("测试 2: Google Sheets 连接")
    print("=" * 70)

    try:
        ws = get_worksheet()
        print(f"\n✓ 成功连接到工作表!")
        return ws
    except Exception as e:
        print(f"\n❌ 连接失败: {e}")
        return None


def test_read_data(ws):
    """测试读取数据"""
    print("\n" + "=" * 70)
    print("测试 3: 读取数据")
    print("=" * 70)

    try:
        # 读取所有数据
        all_values = ws.get_all_values()

        if not all_values:
            print("\n⚠️  工作表为空!")
            return False

        print(f"\n总行数: {len(all_values)}")

        # 显示表头
        if all_values:
            header = all_values[0]
            print(f"\n表头 ({len(header)} 列):")
            for idx, col_name in enumerate(header, 1):
                print(f"  {idx}. {col_name}")

        # 显示前3行数据
        print(f"\n前 3 行数据预览:")
        for idx, row in enumerate(all_values[:3], 1):
            print(f"\n行 {idx}:")
            if idx == 1:
                # 表头行，显示列名
                for col in row:
                    print(f"  - {col}")
            else:
                # 数据行，配对显示
                for col_idx, value in enumerate(row):
                    col_name = all_values[0][col_idx] if col_idx < len(all_values[0]) else f"Column{col_idx+1}"
                    print(f"  {col_name}: {value}")

        print("\n✓ 数据读取成功")
        return True

    except Exception as e:
        print(f"\n❌ 读取数据失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_load_tasks(ws):
    """测试加载待发送任务"""
    print("\n" + "=" * 70)
    print("测试 4: 加载待发送任务")
    print("=" * 70)

    try:
        tasks, col_map = load_tasks(ws)

        print(f"\n列映射:")
        for col_name, col_idx in col_map.items():
            print(f"  {col_name} -> 第 {col_idx} 列")

        print(f"\n找到 {len(tasks)} 个待发送任务 (status='to send')")

        if tasks:
            print(f"\n前 3 个任务:")
            for idx, task in enumerate(tasks[:3], 1):
                print(f"\n任务 {idx}:")
                print(f"  行号: {task['row']}")
                print(f"  姓名: {task['name']}")
                print(f"  邮箱: {task['email']}")
                print(f"  状态: {task['status']}")
        else:
            print("\n⚠️  没有找到状态为 'to send' 的任务")
            print("提示: 请在 Google Sheet 中将某些行的 status 列设置为 'to send'")

        print("\n✓ 任务加载成功")
        return True

    except Exception as e:
        print(f"\n❌ 加载任务失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 70)
    print("Google Sheets 连接测试")
    print("=" * 70)

    # 测试 1: 配置解析
    if not test_config_parsing():
        print("\n❌ 配置解析失败，终止测试")
        return

    # 测试 2: 连接 Google Sheets
    ws = test_sheet_connection()
    if not ws:
        print("\n❌ 无法连接到 Google Sheets，终止测试")
        print("\n常见问题:")
        print("  1. 检查 credentials.json 是否存在且有效")
        print("  2. 检查是否已将 Sheet 分享给服务账号邮箱")
        print("  3. 检查代理设置是否正确")
        return

    # 测试 3: 读取数据
    if not test_read_data(ws):
        print("\n❌ 无法读取数据")
        return

    # 测试 4: 加载任务
    test_load_tasks(ws)

    print("\n" + "=" * 70)
    print("✓ 所有测试完成!")
    print("=" * 70)


if __name__ == "__main__":
    main()
