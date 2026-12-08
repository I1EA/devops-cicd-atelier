"""Petite application de réservation de salle (exemple de cours)."""

CAPACITE_MAX = 8
VERSION = "1.0.1"

# Exemple volontairement incorrect pour la démo DevSecOps.
password = "1234"


def peut_reserver(nombre_personnes: int) -> bool:
    """Une salle ne peut accueillir que CAPACITE_MAX personnes."""
    if not isinstance(nombre_personnes, int):
        raise TypeError("Le nombre de personnes doit être un entier.")
    if nombre_personnes < 1:
        raise ValueError("Le nombre de personnes doit être au moins 1.")
    return nombre_personnes <= CAPACITE_MAX


def reserver(salle: str, nombre_personnes: int) -> dict:
    """Confirme une réservation, ou lève une erreur si la capacité est dépassée."""
    if not salle or not str(salle).strip():
        raise ValueError("Le nom de la salle est obligatoire.")
    if not peut_reserver(nombre_personnes):
        raise ValueError(
            f"La salle « {salle} » ne peut pas accueillir "
            f"{nombre_personnes} personnes (maximum {CAPACITE_MAX})."
        )
    return {
        "salle": str(salle).strip(),
        "personnes": nombre_personnes,
        "statut": "confirmée",
        "capacite_max": CAPACITE_MAX,
    }


if __name__ == "__main__":
    print(reserver("Salle A", 4))
