import random

from utils.spintax import parse_spintax

"""
模板配置与渲染逻辑：
- 使用 Spintax + 多句组合，最大化模板多样性，降低“垃圾邮件”风险
- 每个阶段（1/2/3）都可以有不同的沟通重点
"""


TEMPLATES = {
    1: {
        # 初次接触：简单自我介绍 + 工厂背景
        "subject": (
            "{Quick|Brief|Short|Simple} {hello|hi|intro|note|message|greetings} "
            "{from|about} {a|our|your potential|an} "
            "{massage chair|massage recliner|relaxation chair|massage equipment} "
            "{factory|manufacturer|supplier|maker|team} in {China|Fujian, China}"
        ),
        "body": (
            "{Hi|Hello|Hey|Hey there|Greetings} {name},\n\n"
            "{Hope you're doing well|Hope this finds you well|Hope you're having a good day|Trust you're well}! "
            "{I'm|We're} {reaching out|writing|dropping a line|getting in touch} from a "
            "{massage chair|massage recliner|relaxation chair} "
            "{factory|manufacturer|production team} in {China||Fujian, China}. "
            "{We focus on|We specialize in|We're into|We handle|We do} "
            "{OEM|ODM|OEM/ODM|custom|private label} {projects|work|production|stuff}.\n\n"
            "{We're currently|We've been|Right now we're|These days we're} "
            "{working with|supplying|partnering with|helping out|supporting} "
            "{brands|companies|businesses|folks|teams} in "
            "{Europe|the US|North America|Asia|Australia|overseas markets|international markets} "
            "who {need|want|are after|are looking for|prefer} "
            "{solid|reliable|good|quality|dependable|long-term} "
            "{partners|suppliers|connections|relationships} for "
            "{different|various|quality|well-made|popular} massage chairs.\n\n"
            "{If you're interested|If this sounds good|If you'd like to know more|If this fits what you need|If you're curious}, "
            "{I'd love to|I can|happy to|I could|let me} {share|show|send over|forward|give you} "
            "{a few|some|2-3|several|a couple of} {models|options|designs|products|examples} "
            "{we've got|we have|we're working on|that might work|that could fit}.\n\n"
            "{Would|Could|Does|Can|Might} a {quick|short|brief|casual|15-minute} "
            "{call|chat|talk|conversation|catch-up} {work for you|fit your schedule|sound good|be possible|make sense} "
            "{sometime|maybe|perhaps} {this week|next week|soon|in the next few days}?\n\n"
            "{Best regards|Cheers|Best|Regards|Thanks},\n"
            "Joey Chen\n"
            "Fujian Lohas Technology\n"
            "www.fjlohas.com \n"
            "WA +86 18959339019"
        ),
    },
    2: {
        # 第二次跟进：强调价格/质量/合作模式
        "subject": (
            "{Following up|Checking in|Touching base|Circling back|Quick follow-up|Just checking|Hey again} "
            "{on|about|regarding|re:|related to} "
            "{massage chair|massage recliner|relaxation chair|massage stuff|our chat} "
            "{discussion|talk|conversation|inquiry|chat|topic}"
        ),
        "body": (
            "{Hi|Hey|Hello|Hey there|Hi again} {name},\n\n"
            "{Just|Wanted to|Thought I'd|I'm just} {checking in|following up|touching base|circling back|reaching out again} "
            "on my {last|previous|earlier|recent} {message|email|note}. "
            "{Totally understand if you're busy|No worries if you missed it|I know things get hectic|Just wanted to reconnect}!\n\n"
            "{We can|We're flexible to|We're able to|We've got the option to|We do} "
            "{work with|handle|support|accommodate|manage} "
            "{smaller orders|trial orders|flexible quantities|lower MOQs|custom batch sizes} "
            "{and even|plus|and also|including|as well as} "
            "{mix models|mix different products|combine varieties|do mixed containers|variety packs}. "
            "{All our stuff is|Everything's|Products are|Our designs are} "
            "{EN/UL|CE|ETL|certification|internationally certified}-ready {too|as well|btw}.\n\n"
            "{If you|Feel free to|You can|Don't hesitate to|Happy if you} "
            "{share|tell me|let me know|send over|mention} what {you're looking for|works for you|you need|fits your market|you have in mind}, "
            "{and I'll|I can|I'd be happy to|let me|I'll be glad to} "
            "{put together|send|share|prepare|send over} {some|a few|several|a couple of} "
            "{good options|suitable models|fitting choices|relevant products|things that match}.\n\n"
            "{Let me know|Would love to hear back|Hit me back|Drop me a line|Feel free to reply} "
            "if {you want more info|you'd like to chat|this interests you|you need anything|I can help}!\n\n"
            "{Best regards|Cheers|Best|Regards|Thanks},\n"
            "Joey Chen\n"
            "Fujian Lohas Technology\n"
            "www.fjlohas.com\n"
            "WA +86 18959339019"
        ),
    }
}


def render_template(template: str, name: str) -> str:
    """先替换 {name} 占位符，再解析 Spintax。"""
    with_name = template.replace("{name}", name or "")
    return parse_spintax(with_name)


def choose_template(template_index: int):
    """
    随机选择一个模板阶段（1/2/3），返回：
    - seed: 模板编号，用于回写 Variation_Seed
    - subject_tpl: 原始 subject 模板
    - body_tpl: 原始 body 模板
    """
    # seed = random.choice(list(TEMPLATES.keys()))
    tpl = TEMPLATES[template_index]
    return template_index, tpl["subject"], tpl["body"]


