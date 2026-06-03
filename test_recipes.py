import pytest

from recipes import DietaryRecipe, Ingredient, Recipe, ShoppingList


def test_ingredient_creation():
    ingredient = Ingredient("Мука", 500, "г")

    assert ingredient.name == "Мука"
    assert ingredient.quantity == 500.0
    assert ingredient.unit == "г"


def test_ingredient_str():
    ingredient = Ingredient("Мука", 500, "г")

    assert str(ingredient) == "Мука: 500.0 г"


@pytest.mark.parametrize(
    "first, second, expected",
    [
        (Ingredient("Мука", 500, "г"), Ingredient("Мука", 100, "г"), True),
        (Ingredient("Мука", 500, "кг"), Ingredient("Мука", 500, "г"), False),
        (Ingredient("Сахар", 500, "г"), Ingredient("Мука", 500, "г"), False),
    ],
)
def test_ingredient_eq(first, second, expected):
    assert (first == second) == expected


def test_recipe_creation():
    recipe = Recipe("Пицца")

    assert recipe.title == "Пицца"
    assert recipe.ingredients == []


def test_recipe_add_ingredient():
    recipe = Recipe("Пицца")
    ingredient = Ingredient("Мука", 500, "г")

    recipe.add_ingredient(ingredient)

    assert recipe.ingredients == [ingredient]


def test_recipe_add_ingredient_combines_duplicates():
    recipe = Recipe("Пицца")

    recipe.add_ingredient(Ingredient("Мука", 500, "г"))
    recipe.add_ingredient(Ingredient("Мука", 200, "г"))

    assert len(recipe.ingredients) == 1
    assert recipe.ingredients[0].name == "Мука"
    assert recipe.ingredients[0].quantity == 700.0
    assert recipe.ingredients[0].unit == "г"


def test_recipe_scale_returns_new_recipe_and_keeps_original():
    recipe = Recipe("Пицца")
    recipe.add_ingredient(Ingredient("Мука", 500, "г"))

    scaled_recipe = recipe.scale(2)

    assert scaled_recipe is not recipe
    assert isinstance(scaled_recipe, Recipe)
    assert scaled_recipe.title == "Пицца"
    assert scaled_recipe.ingredients[0].quantity == 1000.0
    assert recipe.ingredients[0].quantity == 500.0


@pytest.mark.parametrize("ratio", [0, -1])
def test_recipe_scale_invalid_ratio_raises_value_error(ratio):
    recipe = Recipe("Пицца")

    with pytest.raises(ValueError):
        recipe.scale(ratio)


def test_recipe_len_returns_unique_ingredients_count():
    recipe = Recipe("Пицца")

    recipe.add_ingredient(Ingredient("Мука", 500, "г"))
    recipe.add_ingredient(Ingredient("Мука", 200, "г"))
    recipe.add_ingredient(Ingredient("Вода", 100, "мл"))

    assert len(recipe) == 2


def test_shopping_list_add_recipe():
    recipe = Recipe("Пицца")
    recipe.add_ingredient(Ingredient("Мука", 500, "г"))
    shopping_list = ShoppingList()

    shopping_list.add_recipe(recipe, 2)

    result = shopping_list.get_list()
    assert result == [Ingredient("Мука", 1000, "г")]
    assert result[0].quantity == 1000.0


def test_shopping_list_add_recipe_invalid_portions_raises_value_error():
    recipe = Recipe("Пицца")
    shopping_list = ShoppingList()

    with pytest.raises(ValueError):
        shopping_list.add_recipe(recipe, 0)


def test_shopping_list_remove_recipe():
    pizza = Recipe("Пицца")
    pizza.add_ingredient(Ingredient("Мука", 500, "г"))
    salad = Recipe("Салат")
    salad.add_ingredient(Ingredient("Огурец", 2, "шт"))
    shopping_list = ShoppingList()
    shopping_list.add_recipe(pizza, 1)
    shopping_list.add_recipe(salad, 1)

    shopping_list.remove_recipe("Пицца")

    result = shopping_list.get_list()
    assert result == [Ingredient("Огурец", 2, "шт")]
    assert result[0].quantity == 2.0


def test_shopping_list_remove_missing_recipe_does_nothing():
    recipe = Recipe("Пицца")
    recipe.add_ingredient(Ingredient("Мука", 500, "г"))
    shopping_list = ShoppingList()
    shopping_list.add_recipe(recipe, 1)

    shopping_list.remove_recipe("Суп")

    result = shopping_list.get_list()
    assert result == [Ingredient("Мука", 500, "г")]
    assert result[0].quantity == 500.0


def test_shopping_list_get_list_combines_and_sorts_ingredients():
    pizza = Recipe("Пицца")
    pizza.add_ingredient(Ingredient("Мука", 500, "г"))
    pizza.add_ingredient(Ingredient("Сыр", 200, "г"))
    pie = Recipe("Пирог")
    pie.add_ingredient(Ingredient("Мука", 300, "г"))
    pie.add_ingredient(Ingredient("Яйцо", 2, "шт"))
    shopping_list = ShoppingList()

    shopping_list.add_recipe(pizza, 1)
    shopping_list.add_recipe(pie, 2)

    result = shopping_list.get_list()
    assert result == [
        Ingredient("Мука", 1100, "г"),
        Ingredient("Сыр", 200, "г"),
        Ingredient("Яйцо", 4, "шт"),
    ]
    assert [ingredient.quantity for ingredient in result] == [1100.0, 200.0, 4.0]


def test_shopping_list_add_combines_lists_without_changing_originals():
    pizza = Recipe("Пицца")
    pizza.add_ingredient(Ingredient("Мука", 500, "г"))
    salad = Recipe("Салат")
    salad.add_ingredient(Ingredient("Огурец", 2, "шт"))
    first_list = ShoppingList()
    second_list = ShoppingList()
    first_list.add_recipe(pizza, 1)
    second_list.add_recipe(salad, 1)

    combined_list = first_list + second_list

    assert combined_list is not first_list
    assert combined_list is not second_list
    assert len(first_list.get_list()) == 1
    assert len(second_list.get_list()) == 1
    assert combined_list.get_list() == [
        Ingredient("Мука", 500, "г"),
        Ingredient("Огурец", 2, "шт"),
    ]


def test_dietary_recipe_scale_returns_dietary_recipe():
    recipe = DietaryRecipe("Пицца", "веган", [Ingredient("Мука", 500, "г")])

    scaled_recipe = recipe.scale(2)

    assert isinstance(scaled_recipe, DietaryRecipe)
    assert scaled_recipe.title == "Пицца"
    assert scaled_recipe.diet_type == "веган"
    assert scaled_recipe.ingredients[0].quantity == 1000.0
    assert recipe.ingredients[0].quantity == 500.0


def test_dietary_recipe_str_adds_diet_type_prefix():
    recipe = DietaryRecipe("Пицца", "веган", [Ingredient("Мука", 500, "г")])

    assert str(recipe) == "[веган] Пицца:\nМука: 500.0 г"
