import enum

from typing import Optional

import re
import string

from django.core.exceptions import ValidationError

from django.utils.translation import gettext_lazy as _

from .models import User


class ValidatorError(enum.Enum):
    SPEC_SYMBOL = _('Пароль должен содержать специальный символ.')
    CAPITAL_LETTER = _('Пароль должен содержать заглавную букву.')


class SpecSymbolValidator:
    def __init__(self, symbols: str = string.punctuation) -> None:
        self.symbols: str = symbols

    def validate(self, password: str, user: Optional[User] = None) -> None:
        if not re.findall(f'[{self.symbols}]', password):
            raise ValidationError(
                ValidatorError.SPEC_SYMBOL.value + f' ({self.symbols})',
                code='spec_symbol'
            )

    def get_help_text(self) -> str:
        return ValidatorError.SPEC_SYMBOL.value


class UppercaseValidator:
    def validate(self, password: str, user: Optional[User] = None) -> None:
        if not re.findall('[A-Z]', password):
            raise ValidationError(ValidatorError.CAPITAL_LETTER.value, code='capital_letter')

    def get_help_text(self) -> str:
        return ValidatorError.CAPITAL_LETTER.value
