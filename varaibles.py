from dataclasses import dataclass


@dataclass
class Specialites:
    original_all: tuple[str, ...]
    available: tuple[str, ...]
    ui_names: tuple[str, ...]
    original_to_ui: dict[str, str]


@dataclass
class Doublettes:
    original_all: tuple[str, ...]
    available: tuple[str, ...]
    ui_names: tuple[str, ...]
    original_to_ui: dict[str, str]


SPECIALITES = Specialites(
    original_all=(
        "Art",
        "Biologie/Ecologie",
        "Histoire-Géographie, Géopolitique et Sciences politiques",
        "Humanités, Littérature et Philosophie",
        "Littérature et langues et cultures de l'Antiquité",
        "Mathématiques Spécialité",
        "Numérique et Sciences Informatiques",
        "Physique-Chimie Spécialité",
        "Sciences Economiques et Sociales Spécialité",
        "Sciences de l'ingénieur et sciences physiques",
        "Sciences de la vie et de la Terre Spécialité",
        "Langues, littératures et cultures étrangères et régionales",
        "Éducation physique, pratiques et culture sportives",
    ),
    available=(
        "Mathématiques Spécialité",
        "Physique-Chimie Spécialité",
        "Sciences de la vie et de la Terre Spécialité",
        "Histoire-Géographie, Géopolitique et Sciences politiques",
        "Sciences Economiques et Sociales Spécialité",
        "Langues, littératures et cultures étrangères et régionales",
        "Numérique et Sciences Informatiques",
        "Humanités, Littérature et Philosophie",
        "Littérature et langues et cultures de l'Antiquité",
    ),
    ui_names=(
        "Maths",
        "Physique-chimie",
        "SVT",
        "HGGSP",
        "SES",
        "LLCER",
        "NSI",
        "HLP",
        "LCA",
    ),
    original_to_ui={
        "Mathématiques Spécialité": "Maths",
        "Physique-Chimie Spécialité": "Physique-chimie",
        "Sciences de la vie et de la Terre Spécialité": "SVT",
        "Histoire-Géographie, Géopolitique et Sciences politiques": "HGGSP",
        "Sciences Economiques et Sociales Spécialité": "SES",
        "Langues, littératures et cultures étrangères et régionales": "LLCER",
        "Numérique et Sciences Informatiques": "NSI",
        "Humanités, Littérature et Philosophie": "HLP",
        "Littérature et langues et cultures de l'Antiquité": "LCA",
    },
)


DOUBLETTES = Doublettes(
    original_all=tuple(
        f"{a},{b}"
        for i, a in enumerate(SPECIALITES.original_all)
        for j, b in enumerate(SPECIALITES.original_all)
        if i < j
    ),
    available=tuple(
        f"{a},{b}"
        for i, a in enumerate(SPECIALITES.available)
        for j, b in enumerate(SPECIALITES.available)
        if i < j
    ),
    ui_names=tuple(
        f"{SPECIALITES.original_to_ui[a]} + {SPECIALITES.original_to_ui[b]}"
        for i, a in enumerate(SPECIALITES.available)
        for j, b in enumerate(SPECIALITES.available)
        if i < j
    ),
    original_to_ui={
        f"{a},{b}": f"{SPECIALITES.original_to_ui[a]} + {SPECIALITES.original_to_ui[b]}"
        for i, a in enumerate(SPECIALITES.available)
        for j, b in enumerate(SPECIALITES.available)
        if i < j
    },
)
