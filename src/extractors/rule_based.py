import re
from typing import Dict, List


def extract_rule_based_fields(text: str) -> Dict[str, List[str]]:
    email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    phone_pattern = r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3}\)?[\s-]?)\d{3}[\s-]?\d{4}"
    money_pattern = r"(?:\$|USD\s?)\d+(?:,\d{3})*(?:\.\d{2})?"

    emails = sorted({match.rstrip(".,;:!?") for match in re.findall(email_pattern, text)})
    phones = sorted(set(re.findall(phone_pattern, text)))
    money_amounts = sorted(set(re.findall(money_pattern, text, flags=re.IGNORECASE)))

    return {
        "emails": emails,
        "phones": phones,
        "money_amounts": money_amounts,
    }
