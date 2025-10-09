# واجهة توافقية للاستيراد من core.i18n
from .languages import LANGS
from .translations import _DEF_TEXTS
from .functions import get_text, init_language

__all__ = ["LANGS", "_DEF_TEXTS", "get_text", "init_language"]