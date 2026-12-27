
ALLERGEN_ALIASES = {
    "peanuts": "peanut",
    "milk": "dairy",
    "eggs": "egg",
    "tree nuts": "tree_nut",
    "tree nut": "tree_nut",
    "tree_nuts": "tree_nut",
    "soybeans": "soy"
}


def normalize_allergen(value):
    value = value.strip().lower()
    return ALLERGEN_ALIASES.get(value, value)


def is_diet_compatible(diet, dish):

    if diet == "veg":
        return dish.veg_type == "veg"

    if diet == "jain":
        return (
            dish.veg_type == "veg"
            and dish.jain_friendly
        )

    if diet == "eggetarian":
        return dish.veg_type in ("veg", "egg")

    if diet == "nonveg":
        return dish.veg_type in ("veg", "egg", "nonveg")

    return False


def get_conflicting_allergens(user, dish):

    user_allergens = {
        normalize_allergen(a)
        for a in user.allergens
    }

    dish_allergens = {
        normalize_allergen(a)
        for a in dish.allergens
    }

    return sorted(user_allergens & dish_allergens)


def check_dish_safety(user, dish):

    if not is_diet_compatible(user.diet, dish):
        return {
            "safe": False,
            "reason": "Dish violates user's dietary preference"
        }

    conflicts = get_conflicting_allergens(user, dish)

    if conflicts:
        return {
            "safe": False,
            "reason": "Dish contains restricted allergens",
            "allergens": conflicts
        }

    return {
        "safe": True,
        "reason": None
    }
