import re
import random

def parse_spintax(text):
    """
    递归解析 Spintax 格式: {option1|option2|option3}
    支持嵌套格式: {Hi|{Hello|Hey}}
    """
    # 查找最内层的花括号内容
    pattern = re.compile(r'\{([^{}]*)\}')
    
    while True:
        match = pattern.search(text)
        if not match:
            break
        # 从选项中随机选择一个
        options = match.group(1).split('|')
        selected = random.choice(options)
        # 替换掉原始的花括号部分
        text = text[:match.start()] + selected + text[match.end():]
        
    return text

# 测试代码
template = "{Hi|Hello|Dear} {name}, {hope you are doing well|how are things going}."
print(parse_spintax(template.replace("{name}", "John")))