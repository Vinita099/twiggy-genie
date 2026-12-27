
from types import SimpleNamespace
from app.services.safety import check_dish_safety


user = SimpleNamespace(
    diet="veg",
    allergens=["peanut"]
)

safe_dish = SimpleNamespace(
    veg_type="veg",
    jain_friendly=False,
    allergens=["dairy"]
)

allergic_dish = SimpleNamespace(
    veg_type="veg",
    jain_friendly=False,
    allergens=["peanut"]
)

nonveg_dish = SimpleNamespace(
    veg_type="nonveg",
    jain_friendly=False,
    allergens=[]
)

egg_dish = SimpleNamespace(
    veg_type="egg",
    jain_friendly=False,
    allergens=["egg"]
)

jain_dish = SimpleNamespace(
    veg_type="veg",
    jain_friendly=True,
    allergens=[]
)


assert check_dish_safety(user, safe_dish)["safe"]
print("Test 1 PASSED: Vegetarian dish allowed")

assert not check_dish_safety(user, allergic_dish)["safe"]
print("Test 2 PASSED: Peanut dish blocked")

assert not check_dish_safety(user, nonveg_dish)["safe"]
print("Test 3 PASSED: Nonveg dish blocked")

assert not check_dish_safety(user, egg_dish)["safe"]
print("Test 4 PASSED: Egg dish blocked")

user.diet = "jain"

assert not check_dish_safety(user, safe_dish)["safe"]
assert check_dish_safety(user, jain_dish)["safe"]
print("Test 5 PASSED: Jain restriction enforced")

user.diet = "eggetarian"

assert check_dish_safety(user, egg_dish)["safe"]
print("Test 6 PASSED: Egg allowed for eggetarian")

user.allergens = ["eggs"]

assert not check_dish_safety(user, egg_dish)["safe"]
print("Test 7 PASSED: Allergy overrides diet")

print("\nAll safety tests passed!")
