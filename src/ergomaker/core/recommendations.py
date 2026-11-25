from __future__ import annotations
from typing import Sequence
from ergomaker.core.posture_state import PostureStatus

RECOMMENDATIONS: dict[str, str] = {
    "head_tilt": (
        "Ajuste a posição da cabeça: mantenha-a alinhada ao pescoço, "
        "sem inclinar para o lado e evitando projetá-la em direção à tela."
    ),
    "shoulder_asymmetry": "Verifique se os ombros estão relaxados e alinhados.",
    "shoulder_elevation": (
        "Relaxe os ombros e afaste-os das orelhas, mantendo o pescoço alongado."
    ),
    "screen_proximity": (
        "Você está muito próximo da tela. Afaste o tronco e apoie as costas na cadeira."
    ),
    "torso_tilt": (
        "Reposicione-se e procure apoiar adequadamente as costas."
    ),
}

MESSAGE_GOOD = "Postura adequada. Continue assim!"
MESSAGE_UNKNOWN = (
    "Não foi possível avaliar sua postura. "
    "Posicione-se de frente para a câmera, com ombros e cabeça visíveis."
)


def get_recommendation(issue: str) -> str:
    return RECOMMENDATIONS.get(issue, "Ajuste sua postura.")


def get_message(status: PostureStatus, issues: Sequence[str] = ()) -> str:
    # Mensagem principal. ``issues`` deve vir ordenada da mais grave à menos.
    if status is PostureStatus.GOOD:
        return MESSAGE_GOOD
    if status is PostureStatus.UNKNOWN or not issues:
        return MESSAGE_UNKNOWN
    return get_recommendation(issues[0])


def get_all_messages(issues: Sequence[str]) -> list[str]:
    return [get_recommendation(i) for i in issues]